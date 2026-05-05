import database as db
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

BATCH_SIZE_MAX = 5
MINUTES_PER_ORDER = 5
MAX_ACTIVE_ORDERS_PER_COURIER = 4

def get_courier_city_from_user(courier_id):
    result = db.query("""
        SELECT z.city
        FROM Courier c
        JOIN Courier_Zone cz ON c.courier_id = cz.courier_id
        JOIN Zone z ON cz.zone_id = z.zone_id
        WHERE c.courier_id = :courier_id
        LIMIT 1
    """, {"courier_id": courier_id})
    return result.iloc[0]['city'] if not result.empty else None

def get_customer_city_from_address(address_id):
    result = db.query("""
        SELECT z.city
        FROM Customer_Address ca
        JOIN Zone z ON ca.zone_id = z.zone_id
        WHERE ca.address_id = :address_id
    """, {"address_id": address_id})
    return result.iloc[0]['city'] if not result.empty else None

def get_order_city_pair(order_id):
    result = db.query(
        """
        SELECT k.city AS branch_city,
               COALESCE(z.city, ca.city) AS address_city
        FROM `Order` o
        JOIN Branch br ON o.branch_id = br.branch_id
        JOIN Kitchen k ON br.kitchen_id = k.kitchen_id
        JOIN Customer_Address ca ON o.address_id = ca.address_id
        LEFT JOIN Zone z ON ca.zone_id = z.zone_id
        WHERE o.order_id = :order_id
        LIMIT 1
        """,
        {"order_id": order_id},
    )
    if result.empty:
        return None, None
    return str(result.iloc[0]["branch_city"]), str(result.iloc[0]["address_city"])

def get_available_couriers_in_city(city):
    result = db.query("""
        SELECT DISTINCT c.courier_id, u.full_name, c.rating, c.vehicle_type
        FROM Courier c
        JOIN User u ON c.user_id = u.user_id
        JOIN Courier_Zone cz ON c.courier_id = cz.courier_id
        JOIN Zone z ON cz.zone_id = z.zone_id
        WHERE z.city = :city AND c.is_available = TRUE AND u.is_active = 1
        ORDER BY c.rating DESC
    """, {"city": city})
    return result

def count_courier_active_orders(courier_id):
    result = db.query("""
        SELECT COUNT(*) as count
        FROM Delivery d
        WHERE d.courier_id = :courier_id 
        AND d.status IN ('assigned', 'picked_up')
    """, {"courier_id": courier_id})
    return result.iloc[0]['count'] if not result.empty else 0

def calculate_delivery_eta(base_time, batch_size):
    additional_minutes = (batch_size - 1) * MINUTES_PER_ORDER
    return base_time + timedelta(minutes=additional_minutes)

def get_pending_unassigned_orders(city):
    return db.query(
        """
        SELECT o.order_id, o.placed_at
        FROM `Order` o
        JOIN Branch br ON o.branch_id = br.branch_id
        JOIN Kitchen k ON br.kitchen_id = k.kitchen_id
        JOIN Customer_Address ca ON o.address_id = ca.address_id
        LEFT JOIN Zone z ON ca.zone_id = z.zone_id
        LEFT JOIN Delivery d ON d.order_id = o.order_id
        WHERE o.status IN ('pending', 'confirmed')
          AND d.delivery_id IS NULL
          AND k.city = :city
          AND COALESCE(z.city, ca.city) = :city
        ORDER BY o.placed_at ASC, o.order_id ASC
        """,
        {"city": city},
    )

def _assign_one(order_id, courier_row, city, active_count):
    batch_size = min(int(active_count) + 1, BATCH_SIZE_MAX)
    order_result = db.query(
        "SELECT placed_at FROM `Order` WHERE order_id = :order_id",
        {"order_id": order_id},
    )
    if order_result.empty:
        return False

    base_time = order_result.iloc[0]["placed_at"]
    if isinstance(base_time, str):
        from database import _parse_dt
        base_time = _parse_dt(base_time)
    if base_time is None:
        base_time = datetime.now()

    delivery_eta = calculate_delivery_eta(base_time, batch_size)
    waiting_minutes = max(0, int((delivery_eta - base_time).total_seconds() / 60))
    delivery_notes = f"FIFO city batch ({batch_size} orders in {city}). ETA: {waiting_minutes}m"

    inserted = db.execute_get_id(
        """
        INSERT INTO Delivery (order_id, courier_id, status, assigned_at, delivery_notes)
        SELECT :order_id, :courier_id, 'assigned', NOW(), :notes
        WHERE NOT EXISTS (SELECT 1 FROM Delivery WHERE order_id = :order_id)
        """,
        {
            "order_id": order_id,
            "courier_id": int(courier_row["courier_id"]),
            "notes": delivery_notes,
        },
    )
    return bool(inserted)

def assign_pending_orders_fifo(city=None):
    try:
        if city:
            cities = [city]
        else:
            city_rows = db.query(
                """
                SELECT DISTINCT k.city AS city
                FROM `Order` o
                JOIN Branch br ON o.branch_id = br.branch_id
                JOIN Kitchen k ON br.kitchen_id = k.kitchen_id
                LEFT JOIN Delivery d ON d.order_id = o.order_id
                WHERE o.status IN ('pending', 'confirmed')
                  AND d.delivery_id IS NULL
                """
            )
            cities = city_rows["city"].tolist() if not city_rows.empty else []

        assigned_any = False
        for city_name in cities:
            pending_orders = get_pending_unassigned_orders(city_name)
            if pending_orders.empty:
                continue

            couriers = get_available_couriers_in_city(city_name)
            if couriers.empty:
                continue

            courier_load = {}
            for _, c in couriers.iterrows():
                courier_load[int(c["courier_id"])] = int(count_courier_active_orders(int(c["courier_id"])))

            for _, order_row in pending_orders.iterrows():
                eligible = [
                    (courier_id, load)
                    for courier_id, load in courier_load.items()
                    if load < MAX_ACTIVE_ORDERS_PER_COURIER
                ]
                if not eligible:
                    break

                best_courier_id, best_load = sorted(eligible, key=lambda item: (item[1], item[0]))[0]
                courier_row = couriers[couriers["courier_id"] == best_courier_id].iloc[0]
                ok = _assign_one(int(order_row["order_id"]), courier_row, city_name, best_load)
                if ok:
                    courier_load[best_courier_id] = best_load + 1
                    assigned_any = True

        return assigned_any
    except Exception as e:
        logger.error(f"[FIFO ASSIGN ERROR] {e}")
        return False

def assign_courier_to_order(order_id, address_id=None):
    branch_city, address_city = get_order_city_pair(order_id)
    if not branch_city or not address_city or branch_city != address_city:
        logger.warning(f"[ASSIGN] Order {order_id} city mismatch or missing city")
        return False

    assign_pending_orders_fifo(branch_city)
    existing = db.query("SELECT delivery_id FROM Delivery WHERE order_id = :order_id LIMIT 1", {"order_id": order_id})
    return not existing.empty

def get_order_batch_info(order_id):
    result = db.query("""
        SELECT 
            d.delivery_id,
            u.full_name AS courier_name,
            z.city,
            d.delivery_notes,
            d.assigned_at,
            (
                SELECT COUNT(*)
                FROM Delivery d2
                WHERE d2.courier_id = d.courier_id
                  AND d2.status IN ('assigned', 'picked_up')
            ) AS batch_size
        FROM Delivery d
        JOIN Courier c ON d.courier_id = c.courier_id
        JOIN User u ON c.user_id = u.user_id
        JOIN `Order` o ON d.order_id = o.order_id
        JOIN Customer_Address ca ON o.address_id = ca.address_id
        JOIN Zone z ON ca.zone_id = z.zone_id
        WHERE d.order_id = :order_id
    """, {"order_id": order_id})
    
    if result.empty:
        return None
    
    return result.iloc[0].to_dict()

def get_courier_batch_orders(courier_id):
    result = db.query("""
        SELECT 
            d.delivery_id,
            o.order_id,
            c.full_name AS customer_name,
            ca.street,
            ca.area,
            z.city,
            o.total_amount,
            d.status
        FROM Delivery d
        JOIN `Order` o ON d.order_id = o.order_id
        JOIN Customer c ON o.customer_id = c.customer_id
        JOIN Customer_Address ca ON o.address_id = ca.address_id
        JOIN Zone z ON ca.zone_id = z.zone_id
        WHERE d.courier_id = :courier_id
        AND d.status IN ('assigned', 'picked_up')
        ORDER BY d.assigned_at
    """, {"courier_id": courier_id})
    
    return result if not result.empty else None

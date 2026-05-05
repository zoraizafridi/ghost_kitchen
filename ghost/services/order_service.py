from dataclasses import dataclass
from typing import Dict, Optional

from sqlalchemy import text

import database as db


@dataclass
class OrderCreateResult:
    success: bool
    order_id: Optional[int] = None
    customer_id: Optional[int] = None
    address_id: Optional[int] = None
    error: Optional[str] = None


def create_order_atomic(
    *,
    cust_name: str,
    cust_phone: str,
    branch_id: int,
    street: str,
    area: str,
    city: str,
    zone_id: int,
    promo_id_val: Optional[int],
    subtotal: float,
    total_discount: float,
    delivery_fee: float,
    total: float,
    notes: str,
    cart: Dict[int, Dict],
    payment_method: str,
    payment_details: Dict,
) -> OrderCreateResult:
    try:
        with db.get_engine().begin() as conn:
            existing = conn.execute(
                text("SELECT customer_id FROM Customer WHERE phone = :phone LIMIT 1"),
                {"phone": cust_phone},
            ).fetchone()
            if existing:
                customer_id = int(existing[0])
            else:
                guest_email = f"{cust_phone}@guest.com"
                customer_insert = conn.execute(
                    text(
                        """
                        INSERT INTO Customer (full_name, phone, email, password_hash, is_active)
                        VALUES (:n, :p, :e, :h, 1)
                        """
                    ),
                    {"n": cust_name, "p": cust_phone, "e": guest_email, "h": "GUEST_PLACEHOLDER"},
                )
                customer_id = int(customer_insert.lastrowid)

            address_insert = conn.execute(
                text(
                    """
                    INSERT INTO Customer_Address (customer_id, label, street, area, city, zone_id)
                    VALUES (:cid, 'Delivery', :st, :ar, :ci, :zi)
                    """
                ),
                {"cid": customer_id, "st": street, "ar": area, "ci": city, "zi": zone_id},
            )
            address_id = int(address_insert.lastrowid)

            order_insert = conn.execute(
                text(
                    """
                    INSERT INTO `Order` (customer_id, branch_id, address_id, promo_id, status, subtotal, discount_amt, delivery_fee, total_amount, notes)
                    VALUES (:c, :b, :a, :pr, 'pending', :st, :da, :df, :ta, :nt)
                    """
                ),
                {
                    "c": customer_id,
                    "b": branch_id,
                    "a": address_id,
                    "pr": promo_id_val,
                    "st": subtotal,
                    "da": total_discount,
                    "df": delivery_fee,
                    "ta": total,
                    "nt": notes,
                },
            )
            order_id = int(order_insert.lastrowid)

            for iid, ci in cart.items():
                conn.execute(
                    text(
                        """
                        INSERT INTO Order_Item (order_id, item_id, quantity, unit_price, subtotal)
                        VALUES (:o, :i, :q, :u, :s)
                        """
                    ),
                    {
                        "o": order_id,
                        "i": int(iid),
                        "q": int(ci["qty"]),
                        "u": float(ci["price"]),
                        "s": float(ci["price"]) * int(ci["qty"]),
                    },
                )

            conn.execute(
                text(
                    """
                    INSERT INTO Payment (order_id, method, amount, status, transaction_ref)
                    VALUES (:o, :m, :a, :s, :t)
                    """
                ),
                {
                    "o": order_id,
                    "m": payment_method,
                    "a": total,
                    "s": "completed" if payment_method != "cash" else "pending",
                    "t": db.payment_transaction_ref(payment_method, payment_details),
                },
            )

            if db.revenue_ledger_available():
                conn.execute(
                    text(
                        """
                        INSERT INTO Revenue (branch_id, txn_type, reference_id, reference_type, amount, description)
                        VALUES (:bid, 'order_revenue', :oid, 'Order', :amt, CONCAT('Order #', :oid, ' placed'))
                        """
                    ),
                    {"bid": branch_id, "oid": order_id, "amt": total},
                )

            db._invalidate_cached_reads()
            return OrderCreateResult(True, order_id, customer_id, address_id, None)
    except Exception as e:
        db.log_system_error(
            source="order_service.create_order_atomic",
            error_message=str(e),
            context_json={
                "branch_id": branch_id,
                "phone": cust_phone,
                "cart_items": len(cart or {}),
            },
        )
        return OrderCreateResult(False, error=str(e))

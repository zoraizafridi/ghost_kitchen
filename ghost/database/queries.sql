USE ghost_kitchen;


SELECT
    br.branch_id,
    br.name            AS branch_name,
    bd.name            AS brand_name,
    k.name             AS kitchen_name,
    k.city,
    br.status
FROM Branch br
INNER JOIN Brand bd   ON br.brand_id   = bd.brand_id
INNER JOIN Kitchen k  ON br.kitchen_id = k.kitchen_id
ORDER BY k.city, bd.name;


SELECT
    mi.item_id,
    mi.name            AS item_name,
    mi.price,
    c.name             AS category,
    m.name             AS menu_name,
    br.name            AS branch_name,
    bd.name            AS brand_name
FROM Menu_Item mi
INNER JOIN Category c  ON mi.category_id = c.category_id
INNER JOIN Menu m      ON mi.menu_id     = m.menu_id
INNER JOIN Branch br   ON m.branch_id    = br.branch_id
INNER JOIN Brand bd    ON br.brand_id    = bd.brand_id
WHERE mi.is_available = 1
ORDER BY bd.name, c.sort_order, mi.price;


SELECT
    o.order_id,
    c.full_name        AS customer_name,
    br.name            AS branch_name,
    o.status,
    o.total_amount,
    o.placed_at
FROM `Order` o
INNER JOIN Customer c ON o.customer_id = c.customer_id
INNER JOIN Branch br  ON o.branch_id   = br.branch_id
ORDER BY o.placed_at DESC;


SELECT
    o.order_id,
    c.full_name                                                             AS customer_name,
    u.full_name                                                             AS courier_name,
    cr.vehicle_type,
    d.assigned_at,
    d.picked_up_at,
    d.delivered_at,
    TIMESTAMPDIFF(MINUTE, d.assigned_at, d.delivered_at)                   AS total_delivery_min
FROM Delivery d
INNER JOIN `Order` o  ON d.order_id    = o.order_id
INNER JOIN Customer c ON o.customer_id = c.customer_id
INNER JOIN Courier cr ON d.courier_id  = cr.courier_id
INNER JOIN User u     ON cr.user_id    = u.user_id
WHERE d.status = 'delivered'
ORDER BY d.delivered_at DESC;


SELECT
    oi.order_item_id,
    oi.order_id,
    mi.name            AS item_name,
    oi.quantity,
    oi.unit_price,
    oi.options_extra_total,
    oi.subtotal
FROM Order_Item oi
INNER JOIN Menu_Item mi ON oi.item_id = mi.item_id
ORDER BY oi.order_id, oi.order_item_id;


SELECT
    p.payment_id,
    o.order_id,
    c.full_name        AS customer_name,
    p.method,
    p.amount,
    p.status           AS payment_status,
    p.transaction_ref,
    p.paid_at
FROM Payment p
INNER JOIN `Order` o  ON p.order_id    = o.order_id
INNER JOIN Customer c ON o.customer_id = c.customer_id
ORDER BY p.paid_at DESC;


SELECT
    f.feedback_id,
    c.full_name                                                             AS customer_name,
    br.name                                                                 AS branch_name,
    f.food_rating,
    f.delivery_rating,
    ROUND((f.food_rating + f.delivery_rating) / 2, 2)                      AS avg_rating,
    f.comment,
    f.submitted_at
FROM Feedback f
INNER JOIN `Order` o  ON f.order_id    = o.order_id
INNER JOIN Customer c ON f.customer_id = c.customer_id
INNER JOIN Branch br  ON o.branch_id   = br.branch_id
ORDER BY f.submitted_at DESC;


SELECT
    ss.assignment_id,
    u.full_name        AS staff_name,
    br.name            AS branch_name,
    ss.shift_name,
    ss.date,
    ss.start_time,
    ss.end_time,
    ss.status
FROM Staff_Schedule ss
INNER JOIN User u    ON ss.user_id   = u.user_id
INNER JOIN Branch br ON ss.branch_id = br.branch_id
ORDER BY ss.date DESC, ss.start_time;


SELECT
    r.refund_id,
    o.order_id,
    c.full_name        AS customer_name,
    r.amount,
    r.reason,
    r.status           AS refund_status,
    u.full_name        AS initiated_by,
    r.created_at,
    r.resolved_at
FROM Refund r
INNER JOIN Payment p  ON r.payment_id   = p.payment_id
INNER JOIN `Order` o  ON p.order_id     = o.order_id
INNER JOIN Customer c ON o.customer_id  = c.customer_id
INNER JOIN User u     ON r.initiated_by = u.user_id
ORDER BY r.created_at DESC;


SELECT
    mi.name            AS item_name,
    bd.name            AS brand_name,
    i.name             AS ingredient,
    r.quantity_needed,
    i.unit
FROM Recipe r
INNER JOIN Menu_Item mi ON r.item_id       = mi.item_id
INNER JOIN Ingredient i ON r.ingredient_id = i.ingredient_id
INNER JOIN Menu m       ON mi.menu_id      = m.menu_id
INNER JOIN Branch br    ON m.branch_id     = br.branch_id
INNER JOIN Brand bd     ON br.brand_id     = bd.brand_id
ORDER BY mi.name, i.name;


SELECT
    o.order_id,
    c.full_name        AS customer_name,
    o.status           AS order_status,
    o.total_amount,
    f.food_rating,
    f.delivery_rating,
    f.comment
FROM `Order` o
INNER JOIN Customer c ON o.customer_id = c.customer_id
LEFT JOIN  Feedback f ON f.order_id    = o.order_id
ORDER BY o.order_id;


SELECT
    o.order_id,
    c.full_name        AS customer_name,
    o.status           AS order_status,
    d.status           AS delivery_status,
    u.full_name        AS courier_name,
    d.delivered_at
FROM `Order` o
INNER JOIN Customer c ON o.customer_id = c.customer_id
LEFT JOIN  Delivery d ON d.order_id    = o.order_id
LEFT JOIN  Courier cr ON d.courier_id  = cr.courier_id
LEFT JOIN  User u     ON cr.user_id    = u.user_id
ORDER BY o.order_id;


SELECT
    mi.item_id,
    mi.name            AS item_name,
    mi.price           AS base_price,
    opt.name           AS option_name,
    opt.extra_price
FROM Menu_Item mi
LEFT JOIN Item_Customization_Option opt ON opt.item_id = mi.item_id
ORDER BY mi.name, opt.extra_price DESC;


SELECT
    c.customer_id,
    c.full_name,
    c.email,
    c.points_balance,
    COUNT(o.order_id)  AS total_orders
FROM Customer c
LEFT JOIN `Order` o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.full_name, c.email, c.points_balance
ORDER BY total_orders DESC;


SELECT
    br.name            AS branch_name,
    i.name             AS ingredient,
    inv.quantity_on_hand,
    inv.reorder_level,
    inv.alert_triggered,
    inv.qty_at_alert,
    inv.alerted_at,
    inv.alert_resolved
FROM Inventory inv
INNER JOIN Branch br    ON inv.branch_id     = br.branch_id
INNER JOIN Ingredient i ON inv.ingredient_id = i.ingredient_id
WHERE inv.alert_triggered = 1
ORDER BY inv.alerted_at DESC;


SELECT
    po.po_id,
    br.name            AS branch_name,
    s.name             AS supplier_name,
    po.status,
    po.total_cost,
    po.ordered_at,
    po.received_at,
    po.notes
FROM Purchase_Order po
INNER JOIN Branch br  ON po.branch_id   = br.branch_id
INNER JOIN Supplier s ON po.supplier_id = s.supplier_id
ORDER BY po.ordered_at DESC;


SELECT
    br.name                    AS branch_name,
    COUNT(o.order_id)          AS total_orders,
    SUM(o.total_amount)        AS total_revenue,
    AVG(o.total_amount)        AS avg_order_value
FROM `Order` o
INNER JOIN Branch br ON o.branch_id = br.branch_id
WHERE o.status = 'delivered'
GROUP BY br.branch_id, br.name
ORDER BY total_revenue DESC;


SELECT
    bd.name                    AS brand_name,
    COUNT(o.order_id)          AS total_orders,
    SUM(o.total_amount)        AS total_revenue,
    SUM(o.discount_amt)        AS total_discounts_given
FROM `Order` o
INNER JOIN Branch br ON o.branch_id = br.branch_id
INNER JOIN Brand bd  ON br.brand_id = bd.brand_id
GROUP BY bd.brand_id, bd.name
ORDER BY total_revenue DESC;


SELECT
    br.name                                                                 AS branch_name,
    COUNT(f.feedback_id)                                                    AS total_reviews,
    ROUND(AVG(f.food_rating), 2)                                            AS avg_food_rating,
    ROUND(AVG(f.delivery_rating), 2)                                        AS avg_delivery_rating,
    ROUND(AVG((f.food_rating + f.delivery_rating) / 2), 2)                  AS overall_avg
FROM Feedback f
INNER JOIN `Order` o ON f.order_id  = o.order_id
INNER JOIN Branch br ON o.branch_id = br.branch_id
GROUP BY br.branch_id, br.name
ORDER BY overall_avg DESC;


SELECT
    c.full_name,
    c.email,
    COUNT(o.order_id)          AS total_orders,
    SUM(o.total_amount)        AS total_spent,
    MAX(o.placed_at)           AS last_order_date,
    c.points_balance
FROM Customer c
INNER JOIN `Order` o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.full_name, c.email, c.points_balance
ORDER BY total_spent DESC;


SELECT
    mi.name                    AS item_name,
    bd.name                    AS brand_name,
    SUM(oi.quantity)           AS total_quantity_sold,
    SUM(oi.subtotal)           AS total_revenue,
    COUNT(oi.order_item_id)    AS times_ordered
FROM Order_Item oi
INNER JOIN Menu_Item mi ON oi.item_id   = mi.item_id
INNER JOIN Menu m       ON mi.menu_id   = m.menu_id
INNER JOIN Branch br    ON m.branch_id  = br.branch_id
INNER JOIN Brand bd     ON br.brand_id  = bd.brand_id
GROUP BY mi.item_id, mi.name, bd.name
ORDER BY total_quantity_sold DESC;


SELECT
    u.full_name                                                             AS courier_name,
    cr.vehicle_type,
    cr.rating,
    COUNT(d.delivery_id)                                                    AS total_deliveries,
    SUM(CASE WHEN d.status = 'delivered' THEN 1 ELSE 0 END)                AS completed,
    SUM(CASE WHEN d.status = 'failed'    THEN 1 ELSE 0 END)                AS failed,
    ROUND(AVG(TIMESTAMPDIFF(MINUTE, d.assigned_at, d.delivered_at)), 1)    AS avg_delivery_min
FROM Courier cr
INNER JOIN User u     ON cr.user_id    = u.user_id
LEFT JOIN  Delivery d ON d.courier_id  = cr.courier_id
GROUP BY cr.courier_id, u.full_name, cr.vehicle_type, cr.rating
ORDER BY completed DESC;


SELECT
    p.code,
    p.discount_type,
    p.discount_value,
    p.used_count,
    p.max_uses,
    ROUND((p.used_count / p.max_uses) * 100, 1)                            AS usage_pct,
    SUM(o.discount_amt)                                                    AS total_discount_given,
    COUNT(o.order_id)                                                      AS orders_used_on
FROM Promo_Code p
LEFT JOIN `Order` o ON o.promo_id = p.promo_id
GROUP BY
    p.promo_id,
    p.code,
    p.discount_type,
    p.discount_value,
    p.used_count,
    p.max_uses
ORDER BY p.used_count DESC;


SELECT
    br.name                                                                 AS branch_name,
    COUNT(inv.inventory_id)                                                 AS total_ingredients_tracked,
    SUM(CASE WHEN inv.alert_triggered = 1
             AND  inv.alert_resolved  = 0 THEN 1 ELSE 0 END)               AS active_alerts,
    SUM(CASE WHEN inv.quantity_on_hand <= inv.reorder_level
             THEN 1 ELSE 0 END)                                            AS below_reorder,
    ROUND(AVG(inv.quantity_on_hand), 2)                                    AS avg_stock_qty
FROM Inventory inv
INNER JOIN Branch br ON inv.branch_id = br.branch_id
GROUP BY br.branch_id, br.name
ORDER BY active_alerts DESC;


SELECT
    br.name                                                                 AS branch_name,
    COUNT(ss.assignment_id)                                                 AS total_shifts,
    SUM(CASE WHEN ss.status = 'completed' THEN 1 ELSE 0 END)               AS completed,
    SUM(CASE WHEN ss.status = 'scheduled' THEN 1 ELSE 0 END)               AS upcoming,
    SUM(CASE WHEN ss.status = 'absent'    THEN 1 ELSE 0 END)               AS absences,
    ROUND(
        SUM(CASE WHEN ss.status = 'absent' THEN 1 ELSE 0 END) /
        COUNT(ss.assignment_id) * 100,
    1)                                                                      AS absence_rate_pct
FROM Staff_Schedule ss
INNER JOIN Branch br ON ss.branch_id = br.branch_id
GROUP BY br.branch_id, br.name
ORDER BY absences DESC;


SELECT
    p.method,
    COUNT(p.payment_id)                                                     AS total_transactions,
    SUM(p.amount)                                                           AS total_amount_collected,
    ROUND(AVG(p.amount), 2)                                                 AS avg_transaction_value,
    SUM(CASE WHEN p.status = 'completed' THEN 1 ELSE 0 END)                AS completed,
    SUM(CASE WHEN p.status = 'pending'   THEN 1 ELSE 0 END)                AS pending,
    SUM(CASE WHEN p.status = 'failed'    THEN 1 ELSE 0 END)                AS failed
FROM Payment p
GROUP BY p.method
ORDER BY total_amount_collected DESC;


SELECT
    DATE(o.placed_at)          AS order_date,
    COUNT(o.order_id)          AS total_orders,
    SUM(o.total_amount)        AS daily_revenue,
    SUM(o.discount_amt)        AS total_discounts,
    SUM(o.delivery_fee)        AS total_delivery_fees
FROM `Order` o
WHERE o.status = 'delivered'
GROUP BY DATE(o.placed_at)
ORDER BY order_date DESC;


SELECT
    br.name                    AS branch_name,
    COUNT(inv.inventory_id)    AS alert_count
FROM Inventory inv
INNER JOIN Branch br ON inv.branch_id = br.branch_id
WHERE inv.alert_triggered = 1
  AND inv.alert_resolved  = 0
GROUP BY br.branch_id, br.name
HAVING COUNT(inv.inventory_id) >= 1
ORDER BY alert_count DESC;


SELECT
    c.full_name,
    c.email,
    SUM(o.total_amount)        AS total_spent
FROM Customer c
INNER JOIN `Order` o ON o.customer_id = c.customer_id
WHERE o.status = 'delivered'
GROUP BY c.customer_id, c.full_name, c.email
HAVING SUM(o.total_amount) > (
    SELECT AVG(customer_total)
    FROM (
        SELECT SUM(total_amount) AS customer_total
        FROM `Order`
        WHERE status = 'delivered'
        GROUP BY customer_id
    ) AS sub
)
ORDER BY total_spent DESC;


SELECT
    mi.item_id,
    mi.name            AS item_name,
    mi.price,
    br.name            AS branch_name
FROM Menu_Item mi
INNER JOIN Menu m    ON mi.menu_id  = m.menu_id
INNER JOIN Branch br ON m.branch_id = br.branch_id
WHERE mi.item_id NOT IN (
    SELECT DISTINCT item_id
    FROM Order_Item
)
ORDER BY br.name, mi.name;


SELECT
    br.name                                        AS branch_name,
    ROUND(AVG(o.total_amount), 2)                  AS branch_avg_order_value
FROM `Order` o
INNER JOIN Branch br ON o.branch_id = br.branch_id
WHERE o.status = 'delivered'
GROUP BY br.branch_id, br.name
HAVING AVG(o.total_amount) > (
    SELECT AVG(total_amount)
    FROM `Order`
    WHERE status = 'delivered'
)
ORDER BY branch_avg_order_value DESC;


SELECT
    u.full_name        AS courier_name,
    cr.vehicle_type,
    cr.rating,
    (
        SELECT COUNT(*)
        FROM Courier_Zone cz
        WHERE cz.courier_id = cr.courier_id
    )                  AS zones_assigned
FROM Courier cr
INNER JOIN User u ON cr.user_id = u.user_id
WHERE cr.is_available = 1
  AND (
        SELECT COUNT(*)
        FROM Courier_Zone cz
        WHERE cz.courier_id = cr.courier_id
      ) >= 2
ORDER BY zones_assigned DESC;


SELECT
    c.full_name,
    o.order_id,
    o.total_amount,
    o.status,
    o.placed_at
FROM `Order` o
INNER JOIN Customer c ON o.customer_id = c.customer_id
WHERE o.placed_at = (
    SELECT MAX(o2.placed_at)
    FROM `Order` o2
    WHERE o2.customer_id = o.customer_id
)
ORDER BY o.placed_at DESC;


SELECT
    i.name                                             AS ingredient,
    br.name                                            AS branch_name,
    inv.quantity_on_hand,
    inv.reorder_level,
    (inv.reorder_level - inv.quantity_on_hand)         AS shortage
FROM Inventory inv
INNER JOIN Ingredient i ON inv.ingredient_id = i.ingredient_id
INNER JOIN Branch br    ON inv.branch_id     = br.branch_id
WHERE inv.quantity_on_hand <= inv.reorder_level
ORDER BY shortage DESC;


SELECT
    br.name            AS branch_name,
    c.full_name        AS top_customer,
    SUM(o.total_amount) AS total_spent
FROM `Order` o
INNER JOIN Customer c ON o.customer_id = c.customer_id
INNER JOIN Branch br  ON o.branch_id   = br.branch_id
WHERE o.status = 'delivered'
GROUP BY br.branch_id, br.name, c.customer_id, c.full_name
HAVING SUM(o.total_amount) = (
    SELECT MAX(branch_spend)
    FROM (
        SELECT
            o2.branch_id,
            o2.customer_id,
            SUM(o2.total_amount) AS branch_spend
        FROM `Order` o2
        WHERE o2.status = 'delivered'
        GROUP BY o2.branch_id, o2.customer_id
    ) sub
    WHERE sub.branch_id = br.branch_id
)
ORDER BY br.name;


SELECT
    o.order_id,
    c.full_name        AS customer_name,
    pc.code            AS promo_used,
    o.subtotal,
    o.discount_amt,
    o.total_amount
FROM `Order` o
INNER JOIN Customer c    ON o.customer_id = c.customer_id
INNER JOIN Promo_Code pc ON o.promo_id    = pc.promo_id
WHERE o.discount_amt > 50
ORDER BY o.discount_amt DESC;


SELECT
    u.user_id,
    u.full_name,
    u.email,
    br.name            AS branch_name
FROM User u
LEFT JOIN Branch br ON u.branch_id = br.branch_id
WHERE u.user_id NOT IN (
    SELECT DISTINCT user_id
    FROM Staff_Schedule
)
ORDER BY u.full_name;


SELECT
    o.order_id,
    c.full_name                                                             AS customer,
    br.name                                                                 AS branch,
    bd.name                                                                 AS brand,
    GROUP_CONCAT(mi.name ORDER BY mi.name SEPARATOR ', ')                  AS items_ordered,
    o.subtotal,
    o.discount_amt,
    o.delivery_fee,
    o.total_amount,
    p.method           AS payment_method,
    p.status           AS payment_status,
    d.status           AS delivery_status,
    u.full_name        AS courier
FROM `Order` o
INNER JOIN Customer c    ON o.customer_id = c.customer_id
INNER JOIN Branch br     ON o.branch_id   = br.branch_id
INNER JOIN Brand bd      ON br.brand_id   = bd.brand_id
INNER JOIN Order_Item oi ON oi.order_id   = o.order_id
INNER JOIN Menu_Item mi  ON oi.item_id    = mi.item_id
LEFT JOIN  Payment p     ON p.order_id    = o.order_id
LEFT JOIN  Delivery d    ON d.order_id    = o.order_id
LEFT JOIN  Courier cr    ON d.courier_id  = cr.courier_id
LEFT JOIN  User u        ON cr.user_id    = u.user_id
GROUP BY
    o.order_id,
    c.full_name,
    br.name,
    bd.name,
    o.subtotal,
    o.discount_amt,
    o.delivery_fee,
    o.total_amount,
    p.method,
    p.status,
    d.status,
    u.full_name
ORDER BY o.placed_at DESC;


SELECT
    u.full_name        AS courier_name,
    cr.vehicle_type,
    cr.license_plate,
    cr.is_available,
    cr.rating,
    z.name             AS zone_name,
    z.city,
    z.delivery_fee
FROM Courier_Zone cz
INNER JOIN Courier cr ON cz.courier_id = cr.courier_id
INNER JOIN User u     ON cr.user_id    = u.user_id
INNER JOIN Zone z     ON cz.zone_id    = z.zone_id
ORDER BY u.full_name, z.city;


SELECT
    po.po_id,
    br.name                                                                 AS branch_name,
    s.name                                                                  AS supplier,
    s.contact_person,
    po.status                                                               AS po_status,
    i.name                                                                  AS ingredient,
    poi.quantity_ordered,
    poi.unit_cost,
    ROUND(poi.quantity_ordered * poi.unit_cost, 2)                         AS line_total,
    poi.quantity_received,
    po.ordered_at,
    po.received_at
FROM Purchase_Order_Item poi
INNER JOIN Purchase_Order po ON poi.po_id         = po.po_id
INNER JOIN Branch br         ON po.branch_id      = br.branch_id
INNER JOIN Supplier s        ON po.supplier_id    = s.supplier_id
INNER JOIN Ingredient i      ON poi.ingredient_id = i.ingredient_id
ORDER BY po.ordered_at DESC, po.po_id, i.name;


SELECT
    n.notif_id,
    n.recipient_type,
    CASE
        WHEN n.recipient_type = 'customer' THEN c.full_name
        WHEN n.recipient_type = 'user'     THEN u.full_name
    END                AS recipient_name,
    n.title,
    n.channel,
    n.sent_at
FROM Notification n
LEFT JOIN Customer c ON n.recipient_type = 'customer' AND n.recipient_id = c.customer_id
LEFT JOIN User u     ON n.recipient_type = 'user'     AND n.recipient_id = u.user_id
WHERE n.is_read = 0
ORDER BY n.sent_at DESC;


SELECT
    ss.assignment_id,
    u.full_name        AS staff_name,
    r.name             AS role,
    br.name            AS branch_name,
    ss.shift_name,
    ss.date,
    ss.start_time,
    ss.end_time,
    ss.status
FROM Staff_Schedule ss
INNER JOIN User u            ON ss.user_id   = u.user_id
INNER JOIN Branch br         ON ss.branch_id = br.branch_id
INNER JOIN User_Role_Map urm ON urm.user_id  = u.user_id
INNER JOIN Role r            ON urm.role_id  = r.role_id
ORDER BY ss.date, br.name, ss.start_time;


CREATE OR REPLACE VIEW vw_order_summary AS
SELECT
    o.order_id,
    c.full_name        AS customer_name,
    c.email            AS customer_email,
    br.name            AS branch_name,
    bd.name            AS brand_name,
    o.status           AS order_status,
    o.subtotal,
    o.discount_amt,
    o.delivery_fee,
    o.total_amount,
    o.placed_at,
    p.method           AS payment_method,
    p.status           AS payment_status
FROM `Order` o
INNER JOIN Customer c ON o.customer_id = c.customer_id
INNER JOIN Branch br  ON o.branch_id   = br.branch_id
INNER JOIN Brand bd   ON br.brand_id   = bd.brand_id
LEFT JOIN  Payment p  ON p.order_id    = o.order_id;


CREATE OR REPLACE VIEW vw_branch_revenue AS
SELECT
    br.branch_id,
    br.name                                                                 AS branch_name,
    bd.name                                                                 AS brand_name,
    k.city,
    COUNT(o.order_id)                                                       AS total_orders,
    SUM(o.total_amount)                                                     AS total_revenue,
    ROUND(AVG(o.total_amount), 2)                                           AS avg_order_value,
    SUM(o.discount_amt)                                                     AS total_discounts,
    SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END)                AS cancelled_orders
FROM Branch br
INNER JOIN Brand bd  ON br.brand_id   = bd.brand_id
INNER JOIN Kitchen k ON br.kitchen_id = k.kitchen_id
LEFT JOIN  `Order` o ON o.branch_id   = br.branch_id
GROUP BY br.branch_id, br.name, bd.name, k.city;


CREATE OR REPLACE VIEW vw_courier_performance AS
SELECT
    cr.courier_id,
    u.full_name                                                             AS courier_name,
    cr.vehicle_type,
    cr.rating,
    cr.is_available,
    COUNT(d.delivery_id)                                                    AS total_deliveries,
    SUM(CASE WHEN d.status = 'delivered' THEN 1 ELSE 0 END)                AS successful,
    SUM(CASE WHEN d.status = 'failed'    THEN 1 ELSE 0 END)                AS failed,
    ROUND(AVG(TIMESTAMPDIFF(MINUTE, d.assigned_at, d.delivered_at)), 1)    AS avg_delivery_min
FROM Courier cr
INNER JOIN User u     ON cr.user_id    = u.user_id
LEFT JOIN  Delivery d ON d.courier_id  = cr.courier_id
GROUP BY cr.courier_id, u.full_name, cr.vehicle_type, cr.rating, cr.is_available;


CREATE OR REPLACE VIEW vw_low_inventory AS
SELECT
    inv.inventory_id,
    br.name                                                                 AS branch_name,
    i.name                                                                  AS ingredient,
    i.unit,
    inv.quantity_on_hand,
    inv.reorder_level,
    inv.reorder_quantity,
    inv.alert_triggered,
    inv.alerted_at,
    inv.alert_resolved,
    (inv.reorder_level - inv.quantity_on_hand)                             AS shortage_qty
FROM Inventory inv
INNER JOIN Branch br    ON inv.branch_id     = br.branch_id
INNER JOIN Ingredient i ON inv.ingredient_id = i.ingredient_id
WHERE inv.quantity_on_hand <= inv.reorder_level
   OR inv.alert_triggered   = 1;


CREATE OR REPLACE VIEW vw_customer_loyalty AS
SELECT
    c.customer_id,
    c.full_name,
    c.email,
    c.points_balance,
    c.total_earned,
    c.total_redeemed,
    COUNT(o.order_id)           AS lifetime_orders,
    SUM(o.total_amount)         AS lifetime_spend,
    MAX(o.placed_at)            AS last_order_date,
    CASE
        WHEN c.total_earned >= 1000 THEN 'Gold'
        WHEN c.total_earned >= 500  THEN 'Silver'
        ELSE                             'Bronze'
    END                         AS loyalty_tier
FROM Customer c
LEFT JOIN `Order` o ON o.customer_id = c.customer_id
GROUP BY
    c.customer_id,
    c.full_name,
    c.email,
    c.points_balance,
    c.total_earned,
    c.total_redeemed;


CREATE OR REPLACE VIEW vw_available_menu AS
SELECT
    mi.item_id,
    mi.name            AS item_name,
    mi.price,
    mi.prep_time_min,
    cat.name           AS category,
    m.name             AS menu_name,
    br.name            AS branch_name,
    bd.name            AS brand_name,
    k.city
FROM Menu_Item mi
INNER JOIN Category cat ON mi.category_id = cat.category_id
INNER JOIN Menu m       ON mi.menu_id     = m.menu_id
INNER JOIN Branch br    ON m.branch_id    = br.branch_id
INNER JOIN Brand bd     ON br.brand_id    = bd.brand_id
INNER JOIN Kitchen k    ON br.kitchen_id  = k.kitchen_id
WHERE mi.is_available = 1
  AND mi.status       = 'active'
  AND m.status        = 'active'
  AND br.status       = 'open';


CREATE OR REPLACE VIEW vw_pending_actions AS
SELECT
    'Order'            AS type,
    order_id           AS ref_id,
    status,
    placed_at          AS action_time
FROM `Order`
WHERE status IN ('pending', 'confirmed', 'preparing')

UNION ALL

SELECT
    'Refund',
    r.refund_id,
    r.status,
    r.created_at
FROM Refund r
WHERE r.status = 'pending'

UNION ALL

SELECT
    'Delivery',
    d.delivery_id,
    d.status,
    d.assigned_at
FROM Delivery d
WHERE d.status = 'assigned'

ORDER BY action_time ASC;


CREATE OR REPLACE VIEW vw_daily_performance AS
SELECT
    pm.metric_date,
    br.name            AS branch_name,
    pm.total_orders,
    pm.completed_orders,
    pm.cancelled_orders,
    pm.total_revenue,
    pm.avg_prep_time_min,
    pm.avg_delivery_min,
    pm.avg_rating
FROM Performance_Metrics pm
INNER JOIN Branch br ON pm.branch_id = br.branch_id
WHERE pm.branch_id IS NOT NULL
ORDER BY pm.metric_date DESC, pm.total_revenue DESC;


SELECT * FROM vw_order_summary       WHERE order_status = 'delivered';
SELECT * FROM vw_branch_revenue      ORDER BY total_revenue DESC;
SELECT * FROM vw_courier_performance ORDER BY successful DESC;
SELECT * FROM vw_low_inventory       ORDER BY shortage_qty DESC;
SELECT * FROM vw_customer_loyalty    WHERE loyalty_tier = 'Gold';
SELECT * FROM vw_available_menu      WHERE city = 'Karachi' ORDER BY category, price;
SELECT * FROM vw_pending_actions;
SELECT * FROM vw_daily_performance   ORDER BY total_revenue DESC LIMIT 10;
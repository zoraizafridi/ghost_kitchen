USE ghost_kitchen;

SET GLOBAL event_scheduler = ON;

DELIMITER $$

DROP EVENT IF EXISTS evt_deactivate_expired_promos$$
CREATE EVENT evt_deactivate_expired_promos
ON SCHEDULE EVERY 1 DAY
STARTS (CURRENT_DATE + INTERVAL 1 DAY + INTERVAL 0 HOUR)
DO
BEGIN
    UPDATE Promo_Code
    SET    is_active = 0
    WHERE  is_active = 1
      AND  end_date  < NOW();
END$$


DROP EVENT IF EXISTS evt_daily_branch_metrics$$
CREATE EVENT evt_daily_branch_metrics
ON SCHEDULE EVERY 1 DAY
STARTS (CURRENT_DATE + INTERVAL 1 DAY + INTERVAL 0 HOUR + INTERVAL 5 MINUTE)
DO
BEGIN
    DECLARE v_yesterday DATE;
    SET v_yesterday = CURRENT_DATE - INTERVAL 1 DAY;

    DELETE FROM Performance_Metrics
    WHERE  metric_date = v_yesterday
      AND  branch_id   IS NOT NULL
      AND  courier_id  IS NULL;

    INSERT INTO Performance_Metrics (
        branch_id, courier_id, metric_date,
        total_orders, completed_orders, cancelled_orders,
        total_revenue, total_po_expense, total_expense, net_revenue,
        avg_prep_time_min, avg_delivery_min, avg_rating
    )
    SELECT
        o.branch_id,
        NULL,
        v_yesterday,

        -- orders
        COUNT(o.order_id),
        SUM(CASE WHEN o.status = 'delivered' THEN 1 ELSE 0 END),
        SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END),

        -- revenue from delivered orders
        COALESCE(SUM(CASE WHEN o.status = 'delivered' THEN o.total_amount ELSE 0 END), 0),

        -- PO expenses placed that day
        COALESCE((
            SELECT SUM(po.total_cost)
            FROM   Purchase_Order po
            WHERE  po.branch_id        = o.branch_id
              AND  DATE(po.ordered_at) = v_yesterday
              AND  po.status          != 'cancelled'
        ), 0),

        -- total expenses (PO + salaries + overhead etc.)
        COALESCE((
            SELECT SUM(po.total_cost)
            FROM   Purchase_Order po
            WHERE  po.branch_id        = o.branch_id
              AND  DATE(po.ordered_at) = v_yesterday
              AND  po.status          != 'cancelled'
        ), 0)
        +
        COALESCE((
            SELECT SUM(e.amount)
            FROM   Expense e
            WHERE  e.branch_id    = o.branch_id
              AND  e.expense_date = v_yesterday
        ), 0),

        -- net revenue = revenue - all expenses
        COALESCE(SUM(CASE WHEN o.status = 'delivered' THEN o.total_amount ELSE 0 END), 0)
        -
        COALESCE((
            SELECT SUM(po.total_cost)
            FROM   Purchase_Order po
            WHERE  po.branch_id        = o.branch_id
              AND  DATE(po.ordered_at) = v_yesterday
              AND  po.status          != 'cancelled'
        ), 0)
        -
        COALESCE((
            SELECT SUM(e.amount)
            FROM   Expense e
            WHERE  e.branch_id    = o.branch_id
              AND  e.expense_date = v_yesterday
        ), 0),

        -- averages (unchanged)
        COALESCE((
            SELECT ROUND(AVG(mi.prep_time_min), 2)
            FROM   Order_Item oi2
            JOIN   Menu_Item mi ON mi.item_id = oi2.item_id
            JOIN   `Order` o2   ON o2.order_id = oi2.order_id
            WHERE  o2.branch_id       = o.branch_id
              AND  DATE(o2.placed_at) = v_yesterday
        ), 0),
        COALESCE((
            SELECT ROUND(AVG(TIMESTAMPDIFF(MINUTE, d.assigned_at, d.delivered_at)), 2)
            FROM   Delivery d
            JOIN   `Order` o2 ON o2.order_id = d.order_id
            WHERE  o2.branch_id         = o.branch_id
              AND  d.status             = 'delivered'
              AND  DATE(d.delivered_at) = v_yesterday
        ), 0),
        COALESCE((
            SELECT ROUND(AVG((f.food_rating + f.delivery_rating) / 2), 2)
            FROM   Feedback f
            JOIN   `Order` o2 ON o2.order_id = f.order_id
            WHERE  o2.branch_id        = o.branch_id
              AND  DATE(f.submitted_at) = v_yesterday
        ), 0)

    FROM `Order` o
    WHERE DATE(o.placed_at) = v_yesterday
    GROUP BY o.branch_id;
END$$


DROP EVENT IF EXISTS evt_daily_courier_metrics$$
CREATE EVENT evt_daily_courier_metrics
ON SCHEDULE EVERY 1 DAY
STARTS (CURRENT_DATE + INTERVAL 1 DAY + INTERVAL 0 HOUR + INTERVAL 10 MINUTE)
DO
BEGIN
    DECLARE v_yesterday DATE;
    SET v_yesterday = CURRENT_DATE - INTERVAL 1 DAY;

    DELETE FROM Performance_Metrics
    WHERE  metric_date = v_yesterday
      AND  courier_id  IS NOT NULL
      AND  branch_id   IS NULL;

    INSERT INTO Performance_Metrics (
        branch_id, courier_id, metric_date,
        total_orders, completed_orders, cancelled_orders,
        total_revenue, avg_prep_time_min, avg_delivery_min, avg_rating
    )
    SELECT
        NULL,
        d.courier_id,
        v_yesterday,
        COUNT(d.delivery_id),
        SUM(CASE WHEN d.status = 'delivered' THEN 1 ELSE 0 END),
        SUM(CASE WHEN d.status = 'failed'    THEN 1 ELSE 0 END),
        0,
        0,
        COALESCE(ROUND(AVG(TIMESTAMPDIFF(MINUTE, d.assigned_at, d.delivered_at)), 2), 0),
        COALESCE((
            SELECT ROUND(AVG((f.food_rating + f.delivery_rating) / 2), 2)
            FROM   Feedback f
            JOIN   `Order` o   ON o.order_id   = f.order_id
            JOIN   Delivery d2 ON d2.order_id  = o.order_id
            WHERE  d2.courier_id         = d.courier_id
              AND  DATE(f.submitted_at)  = v_yesterday
        ), 0)
    FROM Delivery d
    WHERE DATE(d.assigned_at) = v_yesterday
    GROUP BY d.courier_id;
END$$

DELIMITER ;
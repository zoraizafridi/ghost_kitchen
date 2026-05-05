USE ghost_kitchen;

DELIMITER $$

DROP FUNCTION IF EXISTS fn_get_order_total$$
CREATE FUNCTION fn_get_order_total(p_order_id INT)
RETURNS DECIMAL(10,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_total DECIMAL(10,2) DEFAULT 0.00;
    SELECT total_amount INTO v_total FROM `Order` WHERE order_id = p_order_id;
    RETURN COALESCE(v_total, 0.00);
END$$


DROP FUNCTION IF EXISTS fn_calculate_loyalty_points$$
CREATE FUNCTION fn_calculate_loyalty_points(p_order_amount DECIMAL(10,2))
RETURNS INT
DETERMINISTIC
NO SQL
BEGIN
    RETURN FLOOR(p_order_amount / 100);
END$$


DROP FUNCTION IF EXISTS fn_get_customer_loyalty_tier$$
CREATE FUNCTION fn_get_customer_loyalty_tier(p_customer_id INT)
RETURNS VARCHAR(10)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_total_earned INT DEFAULT 0;
    SELECT total_earned INTO v_total_earned FROM Customer WHERE customer_id = p_customer_id;
    RETURN CASE
        WHEN v_total_earned >= 1000 THEN 'Gold'
        WHEN v_total_earned >= 500  THEN 'Silver'
        ELSE                             'Bronze'
    END;
END$$


DROP FUNCTION IF EXISTS fn_branch_total_revenue$$
CREATE FUNCTION fn_branch_total_revenue(p_branch_id INT)
RETURNS DECIMAL(12,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_revenue DECIMAL(12,2) DEFAULT 0.00;
    SELECT COALESCE(SUM(total_amount), 0.00) INTO v_revenue
    FROM `Order`
    WHERE branch_id = p_branch_id AND status = 'delivered';
    RETURN v_revenue;
END$$


DROP FUNCTION IF EXISTS fn_is_promo_valid$$
CREATE FUNCTION fn_is_promo_valid(p_code VARCHAR(50))
RETURNS TINYINT
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_active     TINYINT   DEFAULT 0;
    DECLARE v_start      DATETIME;
    DECLARE v_end        DATETIME;
    DECLARE v_max_uses   INT       DEFAULT 0;
    DECLARE v_used_count INT       DEFAULT 0;

    SELECT is_active, start_date, end_date, max_uses, used_count
    INTO   v_active, v_start, v_end, v_max_uses, v_used_count
    FROM   Promo_Code
    WHERE  code = p_code;

    IF v_active = 0                        THEN RETURN 0; END IF;
    IF NOW() NOT BETWEEN v_start AND v_end THEN RETURN 0; END IF;
    IF v_max_uses IS NOT NULL AND v_used_count >= v_max_uses THEN RETURN 0; END IF;

    RETURN 1;
END$$


DROP FUNCTION IF EXISTS fn_courier_avg_delivery_time$$
CREATE FUNCTION fn_courier_avg_delivery_time(p_courier_id INT)
RETURNS DECIMAL(6,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_avg DECIMAL(6,2) DEFAULT 0.00;
    SELECT COALESCE(ROUND(AVG(TIMESTAMPDIFF(MINUTE, assigned_at, delivered_at)), 2), 0.00)
    INTO   v_avg
    FROM   Delivery
    WHERE  courier_id   = p_courier_id
      AND  status       = 'delivered'
      AND  delivered_at IS NOT NULL;
    RETURN v_avg;
END$$


DROP FUNCTION IF EXISTS fn_item_total_sold$$
CREATE FUNCTION fn_item_total_sold(p_item_id INT)
RETURNS INT
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_total INT DEFAULT 0;
    SELECT COALESCE(SUM(quantity), 0) INTO v_total FROM Order_Item WHERE item_id = p_item_id;
    RETURN v_total;
END$$


DROP FUNCTION IF EXISTS fn_apply_discount$$
CREATE FUNCTION fn_apply_discount(
    p_subtotal   DECIMAL(10,2),
    p_promo_code VARCHAR(50)
)
RETURNS DECIMAL(10,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_type  VARCHAR(20);
    DECLARE v_value DECIMAL(8,2);
    DECLARE v_disc  DECIMAL(10,2) DEFAULT 0.00;

    SELECT discount_type, discount_value INTO v_type, v_value
    FROM   Promo_Code
    WHERE  code = p_promo_code;

    IF v_type = 'percentage' THEN
        SET v_disc = ROUND(p_subtotal * v_value / 100, 2);
    ELSEIF v_type = 'fixed_amount' THEN
        SET v_disc = v_value;
    END IF;

    RETURN GREATEST(p_subtotal - v_disc, 0.00);
END$$

DELIMITER ;
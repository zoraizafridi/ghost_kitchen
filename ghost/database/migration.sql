USE ghost_kitchen;

-- Drop redundant scheduling columns from Menu table
ALTER TABLE Menu DROP COLUMN day_of_week;
ALTER TABLE Menu DROP COLUMN avail_from;
ALTER TABLE Menu DROP COLUMN avail_to;

-- Standardize loyalty points to 1 point per 100 PKR
DROP FUNCTION IF EXISTS fn_calculate_loyalty_points;
DELIMITER //
CREATE FUNCTION fn_calculate_loyalty_points(p_order_amount DECIMAL(10,2)) 
RETURNS INT
DETERMINISTIC
BEGIN
    RETURN FLOOR(p_order_amount / 100);
END //
DELIMITER ;
USE ghost_kitchen;

DELIMITER $$


DROP TRIGGER IF EXISTS trg_notify_order_placed$$
CREATE TRIGGER trg_notify_order_placed
AFTER INSERT ON `Order`
FOR EACH ROW
BEGIN
    INSERT INTO Notification (recipient_type, recipient_id, title, message, channel)
    VALUES (
        'customer',
        NEW.customer_id,
        'Order Placed',
        CONCAT('Your order #', NEW.order_id, ' has been placed successfully.'),
        'push'
    );
END$$


DROP TRIGGER IF EXISTS trg_notify_order_status$$
CREATE TRIGGER trg_notify_order_status
AFTER UPDATE ON `Order`
FOR EACH ROW
BEGIN
    IF NEW.status <> OLD.status THEN
        INSERT INTO Notification (recipient_type, recipient_id, title, message, channel)
        VALUES (
            'customer',
            NEW.customer_id,
            CASE NEW.status
                WHEN 'confirmed'        THEN 'Order Confirmed'
                WHEN 'preparing'        THEN 'Order Being Prepared'
                WHEN 'ready'            THEN 'Order Ready for Pickup'
                WHEN 'out_for_delivery' THEN 'Out for Delivery'
                WHEN 'delivered'        THEN 'Order Delivered'
                WHEN 'cancelled'        THEN 'Order Cancelled'
                ELSE                        'Order Update'
            END,
            CONCAT('Your order #', NEW.order_id, ' status: ', NEW.status, '.'),
            'push'
        );
    END IF;
END$$


DROP PROCEDURE IF EXISTS sp_place_order$$
CREATE PROCEDURE sp_place_order(
    IN  p_customer_id    INT,
    IN  p_branch_id      INT,
    IN  p_address_id     INT,
    IN  p_promo_code     VARCHAR(50),
    IN  p_delivery_fee   DECIMAL(8,2),
    IN  p_notes          TEXT,
    IN  p_items          JSON,
    IN  p_payment_method ENUM('cash','card','wallet','online'),
    OUT p_order_id       INT
)
BEGIN
    DECLARE v_promo_id       INT           DEFAULT NULL;
    DECLARE v_discount_type  VARCHAR(20);
    DECLARE v_discount_value DECIMAL(8,2);
    DECLARE v_min_order      DECIMAL(8,2);
    DECLARE v_max_uses       INT;
    DECLARE v_used_count     INT;
    DECLARE v_promo_start    DATETIME;
    DECLARE v_promo_end      DATETIME;
    DECLARE v_promo_active   TINYINT;
    DECLARE v_subtotal       DECIMAL(10,2) DEFAULT 0.00;
    DECLARE v_discount_amt   DECIMAL(8,2)  DEFAULT 0.00;
    DECLARE v_total          DECIMAL(10,2);
    DECLARE v_item_count     INT;
    DECLARE v_idx            INT           DEFAULT 0;
    DECLARE v_item_id        INT;
    DECLARE v_qty            INT;
    DECLARE v_unit_price     DECIMAL(8,2);
    DECLARE v_options        JSON;
    DECLARE v_options_extra  DECIMAL(8,2);
    DECLARE v_line_subtotal  DECIMAL(8,2);
    DECLARE v_addr_owner     INT;
    DECLARE v_zone_id        INT;
    DECLARE v_zone_ok        INT;
    DECLARE v_item_ok        INT;
    DECLARE v_branch_status  VARCHAR(20);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT status INTO v_branch_status FROM Branch WHERE branch_id = p_branch_id;
    IF v_branch_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Branch not found.';
    END IF;
    IF v_branch_status <> 'open' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'This branch is currently not accepting orders.';
    END IF;

    SELECT customer_id INTO v_addr_owner
    FROM   Customer_Address
    WHERE  address_id = p_address_id;

    IF v_addr_owner IS NULL OR v_addr_owner <> p_customer_id THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Address does not belong to this customer.';
    END IF;

    SELECT zone_id INTO v_zone_id
    FROM   Customer_Address
    WHERE  address_id = p_address_id;

    SELECT COUNT(*) INTO v_zone_ok
    FROM   Branch_Zone
    WHERE  branch_id = p_branch_id
      AND  zone_id   = v_zone_id
      AND  is_active = 1;

    IF v_zone_ok = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'This branch does not deliver to your address zone.';
    END IF;

    IF p_promo_code IS NOT NULL THEN
        SELECT promo_id, discount_type, discount_value,
               min_order_amt, max_uses, used_count,
               start_date, end_date, is_active
        INTO   v_promo_id, v_discount_type, v_discount_value,
               v_min_order, v_max_uses, v_used_count,
               v_promo_start, v_promo_end, v_promo_active
        FROM   Promo_Code
        WHERE  code = p_promo_code;

        IF v_promo_id IS NULL THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Promo code not found.';
        END IF;
        IF v_promo_active = 0 THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Promo code is inactive.';
        END IF;
        IF NOW() NOT BETWEEN v_promo_start AND v_promo_end THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Promo code has expired or is not yet valid.';
        END IF;
        IF v_max_uses IS NOT NULL AND v_used_count >= v_max_uses THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Promo code has reached its maximum usage limit.';
        END IF;
    END IF;

    SET v_item_count = JSON_LENGTH(p_items);
    IF v_item_count IS NULL OR v_item_count = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Order must contain at least one item.';
    END IF;

    WHILE v_idx < v_item_count DO
        SET v_item_id       = JSON_UNQUOTE(JSON_EXTRACT(p_items, CONCAT('$[', v_idx, '].item_id')));
        SET v_unit_price    = JSON_UNQUOTE(JSON_EXTRACT(p_items, CONCAT('$[', v_idx, '].unit_price')));
        SET v_qty           = JSON_UNQUOTE(JSON_EXTRACT(p_items, CONCAT('$[', v_idx, '].quantity')));
        SET v_options_extra = COALESCE(JSON_UNQUOTE(JSON_EXTRACT(p_items, CONCAT('$[', v_idx, '].options_extra_total'))), 0);

        SELECT COUNT(*) INTO v_item_ok
        FROM   Menu_Item mi
        JOIN   Menu m ON mi.menu_id = m.menu_id
        WHERE  mi.item_id      = v_item_id
          AND  mi.is_available = 1
          AND  mi.status       = 'active'
          AND  m.branch_id     = p_branch_id
          AND  m.status        = 'active';

        IF v_item_ok = 0 THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'One or more items are unavailable at this branch.';
        END IF;

        SET v_subtotal = v_subtotal + ((v_unit_price + v_options_extra) * v_qty);
        SET v_idx      = v_idx + 1;
    END WHILE;

    IF v_promo_id IS NOT NULL AND v_subtotal < v_min_order THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Order subtotal does not meet the minimum amount for this promo code.';
    END IF;

    IF v_promo_id IS NOT NULL THEN
        IF v_discount_type = 'percentage' THEN
            SET v_discount_amt = ROUND(v_subtotal * v_discount_value / 100, 2);
        ELSE
            SET v_discount_amt = v_discount_value;
        END IF;
    END IF;

    SET v_total = v_subtotal - v_discount_amt + p_delivery_fee;

    INSERT INTO `Order` (
        customer_id, branch_id, address_id, promo_id,
        status, subtotal, discount_amt, delivery_fee, total_amount, notes
    ) VALUES (
        p_customer_id, p_branch_id, p_address_id, v_promo_id,
        'pending', v_subtotal, v_discount_amt, p_delivery_fee, v_total, p_notes
    );

    SET p_order_id = LAST_INSERT_ID();
    SET v_idx = 0;
    WHILE v_idx < v_item_count DO
        SET v_item_id = JSON_UNQUOTE(JSON_EXTRACT(p_items, CONCAT('$[', v_idx, '].item_id')));
        SET v_qty     = JSON_UNQUOTE(JSON_EXTRACT(p_items, CONCAT('$[', v_idx, '].quantity')));
        BEGIN
            DECLARE v_ing_id      INT;
            DECLARE v_qty_needed  DECIMAL(10,3);
            DECLARE v_inv_id      INT;
            DECLARE v_new_qty     DECIMAL(10,3);
            DECLARE done          INT DEFAULT 0;

            DECLARE cur_recipe CURSOR FOR
                SELECT r.ingredient_id, r.quantity_needed
                FROM   Recipe r
                WHERE  r.item_id = v_item_id;

            DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = 1;
            OPEN cur_recipe;
            recipe_loop: LOOP
                FETCH cur_recipe INTO v_ing_id, v_qty_needed;
                IF done THEN LEAVE recipe_loop; END IF;
                SET v_qty_needed = v_qty_needed * v_qty;
                SELECT inventory_id, quantity_on_hand
                INTO   v_inv_id, v_new_qty
                FROM   Inventory
                WHERE  branch_id     = p_branch_id
                  AND  ingredient_id = v_ing_id
                FOR UPDATE;

                IF v_inv_id IS NOT NULL THEN
                    SET v_new_qty = v_new_qty - v_qty_needed;

                    UPDATE Inventory
                    SET    quantity_on_hand = v_new_qty,
                           updated_at       = NOW()
                    WHERE  inventory_id = v_inv_id;
                    INSERT INTO Stock_Transaction
                        (inventory_id, txn_type, quantity, reference_id, note)
                    VALUES
                        (v_inv_id, 'OUT', v_qty_needed, p_order_id,
                         CONCAT('Order #', p_order_id, ' consumption'));

                    UPDATE Inventory
                    SET    alert_triggered   = 0,
                           alert_resolved    = 1,
                           alert_resolved_at = NOW()
                    WHERE  inventory_id    = v_inv_id
                      AND  alert_triggered = 1
                      AND  alert_resolved  = 0
                      AND  quantity_on_hand > reorder_level;
                END IF;

            END LOOP;
            CLOSE cur_recipe;
        END;

        SET v_idx = v_idx + 1;
    END WHILE;
    INSERT INTO Payment (order_id, method, amount, status)
    VALUES (p_order_id, p_payment_method, v_total, 'pending');

    COMMIT;
END$$


DROP PROCEDURE IF EXISTS sp_cancel_order$$
CREATE PROCEDURE sp_cancel_order(
    IN p_order_id INT,
    IN p_user_id  INT
)
BEGIN
    DECLARE v_current_status VARCHAR(30);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT status INTO v_current_status
    FROM   `Order`
    WHERE  order_id = p_order_id
    FOR UPDATE;

    IF v_current_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Order not found.';
    END IF;
    IF v_current_status IN ('out_for_delivery', 'delivered', 'cancelled') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Order cannot be cancelled at its current status.';
    END IF;

    UPDATE `Order`
    SET    status     = 'cancelled',
           updated_at = NOW()
    WHERE  order_id   = p_order_id;

    UPDATE Payment
    SET    status = 'failed'
    WHERE  order_id = p_order_id
      AND  status   = 'pending';

    COMMIT;
END$$


DROP PROCEDURE IF EXISTS sp_assign_courier$$
CREATE PROCEDURE sp_assign_courier(
    IN p_order_id   INT,
    IN p_courier_id INT
)
BEGIN
    DECLARE v_order_status   VARCHAR(30);
    DECLARE v_courier_avail  TINYINT;
    DECLARE v_existing_deliv INT;
    DECLARE v_order_zone     INT;
    DECLARE v_zone_match     INT;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT status INTO v_order_status
    FROM   `Order`
    WHERE  order_id = p_order_id
    FOR UPDATE;

    IF v_order_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Order not found.';
    END IF;
    IF v_order_status NOT IN ('confirmed', 'preparing', 'ready') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Order is not in a state that can be assigned to a courier.';
    END IF;

    SELECT COUNT(*) INTO v_existing_deliv
    FROM   Delivery
    WHERE  order_id = p_order_id;

    IF v_existing_deliv > 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A courier is already assigned to this order.';
    END IF;

    SELECT is_available INTO v_courier_avail
    FROM   Courier
    WHERE  courier_id = p_courier_id
    FOR UPDATE;

    IF v_courier_avail IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Courier not found.';
    END IF;
    IF v_courier_avail = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Courier is currently unavailable.';
    END IF;

    SELECT ca.zone_id INTO v_order_zone
    FROM   `Order` o
    JOIN   Customer_Address ca ON ca.address_id = o.address_id
    WHERE  o.order_id = p_order_id;

    SELECT COUNT(*) INTO v_zone_match
    FROM   Courier_Zone
    WHERE  courier_id = p_courier_id
      AND  zone_id    = v_order_zone;

    IF v_zone_match = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Courier is not authorized to deliver to this zone.';
    END IF;

    INSERT INTO Delivery (order_id, courier_id, status, assigned_at)
    VALUES (p_order_id, p_courier_id, 'assigned', NOW());

    UPDATE Courier
    SET    is_available = 0
    WHERE  courier_id   = p_courier_id;

    UPDATE `Order`
    SET    status     = 'out_for_delivery',
           updated_at = NOW()
    WHERE  order_id   = p_order_id;

    COMMIT;
END$$


DROP PROCEDURE IF EXISTS sp_receive_purchase_order$$
CREATE PROCEDURE sp_receive_purchase_order(
    IN p_po_id INT
)
BEGIN
    DECLARE v_po_status     VARCHAR(20);
    DECLARE v_branch_id     INT;
    DECLARE done            INT DEFAULT FALSE;
    DECLARE v_ingredient_id INT;
    DECLARE v_qty_received  DECIMAL(10,3);
    DECLARE v_inventory_id  INT;

    DECLARE cur_items CURSOR FOR
        SELECT ingredient_id, quantity_received
        FROM   Purchase_Order_Item
        WHERE  po_id             = p_po_id
          AND  quantity_received IS NOT NULL
          AND  quantity_received > 0;

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT status, branch_id INTO v_po_status, v_branch_id
    FROM   Purchase_Order
    WHERE  po_id = p_po_id
    FOR UPDATE;

    IF v_po_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Purchase Order not found.';
    END IF;
    IF v_po_status NOT IN ('sent', 'draft') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Purchase Order has already been received or cancelled.';
    END IF;

    OPEN cur_items;
    read_loop: LOOP
        FETCH cur_items INTO v_ingredient_id, v_qty_received;
        IF done THEN LEAVE read_loop; END IF;

        SELECT inventory_id INTO v_inventory_id
        FROM   Inventory
        WHERE  branch_id     = v_branch_id
          AND  ingredient_id = v_ingredient_id
        LIMIT 1;

        IF v_inventory_id IS NOT NULL THEN
            UPDATE Inventory
            SET    quantity_on_hand = quantity_on_hand + v_qty_received,
                   updated_at       = NOW()
            WHERE  inventory_id     = v_inventory_id;

            INSERT INTO Stock_Transaction (inventory_id, txn_type, quantity, reference_id, note)
            VALUES (v_inventory_id, 'IN', v_qty_received, p_po_id, CONCAT('PO #', p_po_id, ' received'));
        ELSE
            INSERT INTO Inventory (branch_id, ingredient_id, quantity_on_hand, reorder_level, reorder_quantity)
            VALUES (v_branch_id, v_ingredient_id, v_qty_received, 0, 0);

            INSERT INTO Stock_Transaction (inventory_id, txn_type, quantity, reference_id, note)
            VALUES (LAST_INSERT_ID(), 'IN', v_qty_received, p_po_id, CONCAT('PO #', p_po_id, ' - initial stock entry'));
        END IF;
    END LOOP;
    CLOSE cur_items;

    UPDATE Purchase_Order
    SET    status      = 'received',
           received_at = NOW()
    WHERE  po_id       = p_po_id;

    COMMIT;
END$$


DROP PROCEDURE IF EXISTS sp_process_refund$$
CREATE PROCEDURE sp_process_refund(
    IN p_order_id     INT,
    IN p_amount       DECIMAL(10,2),
    IN p_reason       TEXT,
    IN p_initiated_by INT
)
BEGIN
    DECLARE v_payment_id       INT;
    DECLARE v_payment_status   VARCHAR(20);
    DECLARE v_payment_amount   DECIMAL(10,2);
    DECLARE v_already_refunded DECIMAL(10,2) DEFAULT 0.00;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT payment_id, status, amount
    INTO   v_payment_id, v_payment_status, v_payment_amount
    FROM   Payment
    WHERE  order_id = p_order_id
    FOR UPDATE;

    IF v_payment_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'No payment found for this order.';
    END IF;
    IF v_payment_status NOT IN ('completed', 'refunded') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Payment must be completed before a refund can be processed.';
    END IF;

    SELECT COALESCE(SUM(amount), 0) INTO v_already_refunded
    FROM   Refund
    WHERE  payment_id = v_payment_id
      AND  status     = 'approved';

    IF (v_already_refunded + p_amount) > v_payment_amount THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Refund amount exceeds the original payment amount.';
    END IF;

    INSERT INTO Refund (payment_id, amount, reason, status, initiated_by)
    VALUES (v_payment_id, p_amount, p_reason, 'pending', p_initiated_by);

    UPDATE Payment
    SET    status = 'refunded'
    WHERE  payment_id = v_payment_id;

    COMMIT;
END$$


DROP PROCEDURE IF EXISTS sp_update_order_status$$
CREATE PROCEDURE sp_update_order_status(
    IN p_order_id   INT,
    IN p_new_status VARCHAR(30),
    IN p_user_id    INT
)
BEGIN
    DECLARE v_current_status VARCHAR(30);
    DECLARE v_courier_id     INT;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT status INTO v_current_status
    FROM   `Order`
    WHERE  order_id = p_order_id
    FOR UPDATE;

    IF v_current_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Order not found.';
    END IF;

    IF NOT (
        (v_current_status = 'pending'          AND p_new_status IN ('confirmed', 'cancelled'))   OR
        (v_current_status = 'confirmed'        AND p_new_status IN ('preparing', 'cancelled'))   OR
        (v_current_status = 'preparing'        AND p_new_status IN ('ready', 'cancelled'))       OR
        (v_current_status = 'ready'            AND p_new_status =  'out_for_delivery')           OR
        (v_current_status = 'out_for_delivery' AND p_new_status IN ('delivered', 'cancelled'))
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid order status transition.';
    END IF;

    UPDATE `Order`
    SET    status     = p_new_status,
           updated_at = NOW()
    WHERE  order_id   = p_order_id;

    IF p_new_status = 'delivered' THEN
        UPDATE Payment
        SET    status  = 'completed',
               paid_at = NOW()
        WHERE  order_id = p_order_id
          AND  status   = 'pending';

        UPDATE Delivery
        SET    status       = 'delivered',
               delivered_at = NOW()
        WHERE  order_id     = p_order_id;

        SELECT courier_id INTO v_courier_id
        FROM   Delivery
        WHERE  order_id = p_order_id;

        IF v_courier_id IS NOT NULL THEN
            UPDATE Courier
            SET    is_available = 1
            WHERE  courier_id   = v_courier_id;
        END IF;
    END IF;

    IF p_new_status = 'out_for_delivery' THEN
        UPDATE Delivery
        SET    status       = 'picked_up',
               picked_up_at = NOW()
        WHERE  order_id     = p_order_id;
    END IF;

    COMMIT;
END$$


DROP PROCEDURE IF EXISTS sp_get_branch_orders$$
CREATE PROCEDURE sp_get_branch_orders(
    IN p_branch_id INT,
    IN p_status    VARCHAR(30)
)
BEGIN
    SELECT
        o.order_id,
        c.full_name                                                          AS customer_name,
        c.phone                                                              AS customer_phone,
        o.status,
        o.subtotal,
        o.discount_amt,
        o.delivery_fee,
        o.total_amount,
        o.placed_at,
        o.notes,
        GROUP_CONCAT(
            CONCAT(mi.name, ' x', oi.quantity)
            ORDER BY oi.order_item_id
            SEPARATOR ' | '
        )                                                                    AS items_summary
    FROM `Order` o
    INNER JOIN Customer c    ON o.customer_id  = c.customer_id
    INNER JOIN Order_Item oi ON oi.order_id    = o.order_id
    INNER JOIN Menu_Item mi  ON oi.item_id     = mi.item_id
    WHERE o.branch_id = p_branch_id
      AND (p_status IS NULL OR o.status = p_status)
    GROUP BY
        o.order_id, c.full_name, c.phone,
        o.status, o.subtotal, o.discount_amt,
        o.delivery_fee, o.total_amount, o.placed_at, o.notes
    ORDER BY o.placed_at DESC;
END$$


DROP PROCEDURE IF EXISTS sp_add_customer_address$$
CREATE PROCEDURE sp_add_customer_address(
    IN  p_customer_id INT,
    IN  p_label       VARCHAR(50),
    IN  p_street      VARCHAR(255),
    IN  p_area        VARCHAR(100),
    IN  p_city        VARCHAR(100),
    IN  p_zone_id     INT,
    IN  p_is_default  BOOLEAN,
    OUT p_address_id  INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF p_is_default = TRUE THEN
        UPDATE Customer_Address
        SET    is_default = FALSE
        WHERE  customer_id = p_customer_id;
    END IF;

    INSERT INTO Customer_Address (customer_id, label, street, area, city, zone_id, is_default)
    VALUES (p_customer_id, p_label, p_street, p_area, p_city, p_zone_id, p_is_default);

    SET p_address_id = LAST_INSERT_ID();

    COMMIT;
END$$


DROP PROCEDURE IF EXISTS sp_admin_add_menu_item$$
CREATE PROCEDURE sp_admin_add_menu_item(
    IN  p_menu_id       INT,
    IN  p_category_id   INT,
    IN  p_name          VARCHAR(150),
    IN  p_description   TEXT,
    IN  p_price         DECIMAL(8,2),
    IN  p_prep_time_min INT,
    OUT p_item_id       INT
)
BEGIN
    DECLARE v_menu_branch INT;

    SELECT branch_id INTO v_menu_branch FROM Menu WHERE menu_id = p_menu_id;
    IF v_menu_branch IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Menu not found.';
    END IF;

    INSERT INTO Menu_Item (menu_id, category_id, name, description, price, prep_time_min, is_available, status)
    VALUES (p_menu_id, p_category_id, p_name, p_description, p_price, p_prep_time_min, TRUE, 'active');

    SET p_item_id = LAST_INSERT_ID();
END$$


DROP PROCEDURE IF EXISTS sp_admin_toggle_item_availability$$
CREATE PROCEDURE sp_admin_toggle_item_availability(
    IN p_item_id   INT,
    IN p_available BOOLEAN
)
BEGIN
    UPDATE Menu_Item
    SET    is_available = p_available,
           status       = IF(p_available, 'active', 'inactive')
    WHERE  item_id      = p_item_id;

    IF ROW_COUNT() = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Menu item not found.';
    END IF;
END$$


DROP PROCEDURE IF EXISTS sp_admin_create_branch$$
CREATE PROCEDURE sp_admin_create_branch(
    IN  p_brand_id     INT,
    IN  p_kitchen_id   INT,
    IN  p_name         VARCHAR(100),
    IN  p_address      VARCHAR(255),
    IN  p_phone        VARCHAR(20),
    IN  p_opening_time TIME,
    IN  p_closing_time TIME,
    OUT p_branch_id    INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    INSERT INTO Branch (brand_id, kitchen_id, name, address, phone, opening_time, closing_time, status)
    VALUES (p_brand_id, p_kitchen_id, p_name, p_address, p_phone, p_opening_time, p_closing_time, 'open');

    SET p_branch_id = LAST_INSERT_ID();

    COMMIT;
END$$


DROP PROCEDURE IF EXISTS sp_staff_get_active_orders$$
CREATE PROCEDURE sp_staff_get_active_orders(
    IN p_branch_id INT
)
BEGIN
    SELECT
        o.order_id,
        o.status,
        o.placed_at,
        o.notes,
        c.full_name                                                          AS customer_name,
        GROUP_CONCAT(
            CONCAT(mi.name, ' x', oi.quantity,
                   IF(oi.selected_options IS NOT NULL,
                      CONCAT(' [', JSON_UNQUOTE(JSON_EXTRACT(oi.selected_options, '$[0].name')), ']'),
                      '')
            )
            ORDER BY oi.order_item_id
            SEPARATOR ' | '
        )                                                                    AS items,
        SUM(mi.prep_time_min * oi.quantity)                                  AS estimated_prep_min
    FROM `Order` o
    INNER JOIN Customer c    ON o.customer_id  = c.customer_id
    INNER JOIN Order_Item oi ON oi.order_id    = o.order_id
    INNER JOIN Menu_Item mi  ON oi.item_id     = mi.item_id
    WHERE o.branch_id = p_branch_id
      AND o.status    IN ('confirmed', 'preparing')
    GROUP BY
        o.order_id, o.status, o.placed_at, o.notes, c.full_name
    ORDER BY o.placed_at ASC;
END$$


DROP PROCEDURE IF EXISTS sp_redeem_loyalty_points$$
CREATE PROCEDURE sp_redeem_loyalty_points(
    IN p_customer_id INT,
    IN p_points      INT,
    IN p_order_id    INT
)
BEGIN
    DECLARE v_balance    INT;
    DECLARE v_order_cust INT;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT points_balance INTO v_balance
    FROM   Customer
    WHERE  customer_id = p_customer_id
    FOR UPDATE;

    IF v_balance IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Customer not found.';
    END IF;
    IF p_points <= 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Points to redeem must be greater than zero.';
    END IF;
    IF v_balance < p_points THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Insufficient loyalty points balance.';
    END IF;

    SELECT customer_id INTO v_order_cust
    FROM   `Order`
    WHERE  order_id = p_order_id;

    IF v_order_cust IS NULL OR v_order_cust <> p_customer_id THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Order does not belong to this customer.';
    END IF;

    UPDATE Customer
    SET    points_balance     = points_balance - p_points,
           total_redeemed     = total_redeemed + p_points,
           loyalty_updated_at = NOW()
    WHERE  customer_id = p_customer_id;

    COMMIT;
END$$


DELIMITER ;
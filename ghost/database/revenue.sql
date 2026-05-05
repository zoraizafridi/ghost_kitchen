USE ghost_kitchen;

-- Revenue tracking table
CREATE TABLE IF NOT EXISTS Revenue (
    revenue_id    INT           AUTO_INCREMENT PRIMARY KEY,
    branch_id     INT           NOT NULL,
    txn_type ENUM('order_revenue','po_expense','other_expense','adjustment') NOT NULL,
    reference_id  INT,
    reference_type VARCHAR(20),
    amount        DECIMAL(12,2) NOT NULL,
    description   TEXT,
    created_at    DATETIME      DEFAULT NOW(),
    CONSTRAINT fk_revenue_branch FOREIGN KEY (branch_id) REFERENCES Branch(branch_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    

-- Function to auto-receive POs older than 10 minutes
DROP PROCEDURE IF EXISTS sp_auto_receive_pending_pos$$
DELIMITER $$
CREATE PROCEDURE sp_auto_receive_pending_pos()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE v_po_id INT;
    DECLARE v_branch_id INT;
    DECLARE v_ingredient_id INT;
    DECLARE v_qty_received DECIMAL(10,3);
    DECLARE v_inventory_id INT;
    DECLARE cur_pending_pos CURSOR FOR
        SELECT po_id, branch_id
        FROM Purchase_Order
        WHERE status = 'sent'
          AND ordered_at <= DATE_SUB(NOW(), INTERVAL 10 MINUTE);
    
    DECLARE cur_po_items CURSOR FOR
        SELECT ingredient_id, quantity_ordered
        FROM Purchase_Order_Item
        WHERE po_id = v_po_id;
    
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;
    
    OPEN cur_pending_pos;
    process_po_loop: LOOP
        FETCH cur_pending_pos INTO v_po_id, v_branch_id;
        IF done THEN LEAVE process_po_loop; END IF;
        
        START TRANSACTION;
        
        SET done = FALSE;
        OPEN cur_po_items;
        process_item_loop: LOOP
            FETCH cur_po_items INTO v_ingredient_id, v_qty_received;
            IF done THEN LEAVE process_item_loop; END IF;
            
            SELECT inventory_id INTO v_inventory_id
            FROM Inventory
            WHERE branch_id = v_branch_id AND ingredient_id = v_ingredient_id
            LIMIT 1;
            
            IF v_inventory_id IS NOT NULL THEN
                UPDATE Inventory
                SET quantity_on_hand = quantity_on_hand + v_qty_received,
                    updated_at = NOW()
                WHERE inventory_id = v_inventory_id;
                
                INSERT INTO Stock_Transaction (inventory_id, txn_type, quantity, reference_id, note)
                VALUES (v_inventory_id, 'IN', v_qty_received, v_po_id, CONCAT('PO #', v_po_id, ' auto-received'));
            END IF;
        END LOOP;
        CLOSE cur_po_items;
        
        UPDATE Purchase_Order
        SET status = 'received',
            received_at = NOW()
        WHERE po_id = v_po_id;
        
        UPDATE Inventory
        SET alert_triggered = 0,
            alert_resolved = 1,
            alert_resolved_at = NOW()
        WHERE branch_id = v_branch_id
          AND alert_triggered = 1
          AND alert_resolved = 0
          AND quantity_on_hand > reorder_level;
        
        COMMIT;
        SET done = FALSE;
    END LOOP;
    CLOSE cur_pending_pos;
END$$
DELIMITER ;

USE ghost_kitchen;

-- Function Tests
SELECT fn_calculate_loyalty_points(550.00) AS points_test;

-- View Tests
SELECT * FROM vw_order_summary LIMIT 10;

-- Performance / Explain
EXPLAIN SELECT * FROM `Order` WHERE status = 'pending';

-- Extended Tests
SELECT fn_get_order_total(1) AS order_1_total;
SELECT fn_calculate_loyalty_points(1250.00) AS points_earned;
SELECT customer_id, full_name, total_earned, fn_get_customer_loyalty_tier(customer_id) AS tier FROM Customer ORDER BY total_earned DESC;
SELECT branch_id, name AS branch_name, fn_branch_total_revenue(branch_id) AS total_revenue FROM Branch ORDER BY total_revenue DESC;
SELECT code, is_active, start_date, end_date, fn_is_promo_valid(code) AS is_valid_now FROM Promo_Code;
SELECT u.full_name AS courier_name, fn_courier_avg_delivery_time(cr.courier_id) AS avg_delivery_min FROM Courier cr INNER JOIN User u ON cr.user_id = u.user_id;
SELECT item_id, name AS item_name, price, fn_item_total_sold(item_id) AS total_sold FROM Menu_Item ORDER BY total_sold DESC;
SELECT fn_apply_discount(1100.00, 'WELCOME10') AS discounted_total;
SELECT fn_apply_discount(900.00, 'FLAT100') AS discounted_total;

-- Fulltext Search Tests
SELECT mi.item_id, mi.name AS item_name, mi.price, MATCH(mi.name, mi.description) AGAINST ('chicken' IN NATURAL LANGUAGE MODE) AS relevance_score FROM Menu_Item mi WHERE MATCH(mi.name, mi.description) AGAINST ('chicken' IN NATURAL LANGUAGE MODE) ORDER BY relevance_score DESC;
SELECT item_id, name AS item_name, price, description FROM Menu_Item WHERE MATCH(name, description) AGAINST ('+burger -breakfast' IN BOOLEAN MODE);
SELECT item_id, name AS item_name, price FROM Menu_Item WHERE MATCH(name, description) AGAINST ('cheese spicy' IN BOOLEAN MODE);
SELECT item_id, name AS item_name, price, MATCH(name, description) AGAINST ('biryani karahi' IN NATURAL LANGUAGE MODE) AS score FROM Menu_Item WHERE MATCH(name, description) AGAINST ('biryani karahi' IN NATURAL LANGUAGE MODE) ORDER BY score DESC;
SELECT customer_id, full_name, email, phone FROM Customer WHERE MATCH(full_name) AGAINST ('Ahmed Fatima' IN NATURAL LANGUAGE MODE);
SELECT supplier_id, name AS supplier_name, contact_person, phone FROM Supplier WHERE MATCH(name, contact_person) AGAINST ('Meat Fish Seafood' IN NATURAL LANGUAGE MODE);
SELECT f.feedback_id, c.full_name AS customer_name, f.food_rating, f.delivery_rating, f.comment, f.submitted_at FROM Feedback f INNER JOIN Customer c ON f.customer_id = c.customer_id WHERE MATCH(f.comment) AGAINST ('late slow delay' IN BOOLEAN MODE);
SELECT notif_id, title, channel, sent_at FROM Notification WHERE MATCH(title, message) AGAINST ('stock alert low reorder' IN BOOLEAN MODE);
SELECT item_id, name AS item_name, description, price FROM Menu_Item WHERE MATCH(name, description) AGAINST ('"chicken karahi"' IN BOOLEAN MODE);
SELECT mi.item_id, mi.name AS item_name, mi.price, mi.description, MATCH(mi.name, mi.description) AGAINST ('pizza' IN NATURAL LANGUAGE MODE) AS score FROM Menu_Item mi WHERE MATCH(mi.name, mi.description) AGAINST ('pizza' IN NATURAL LANGUAGE MODE) AND mi.is_available = 1 AND mi.status = 'active' AND mi.price < 1000.00 ORDER BY score DESC;

-- Performance Explain Blocks
EXPLAIN SELECT order_id, customer_id, total_amount, placed_at FROM `Order` WHERE status = 'delivered';
EXPLAIN SELECT order_id, status, total_amount FROM `Order` WHERE branch_id = 1;
EXPLAIN SELECT item_id, name, price FROM Menu_Item WHERE is_available = 1 AND status = 'active';
EXPLAIN SELECT inventory_id, branch_id, ingredient_id, qty_at_alert FROM Inventory WHERE alert_triggered = 1;
EXPLAIN SELECT user_id, full_name, is_active FROM User WHERE email = 'omar.farooq@bh.pk';
EXPLAIN SELECT customer_id, full_name, email FROM Customer WHERE phone = '+92-311-1000001';
EXPLAIN SELECT delivery_id, order_id, status, assigned_at FROM Delivery WHERE courier_id = 1;
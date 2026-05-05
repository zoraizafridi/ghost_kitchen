-- Alters.sql: Ghost Kitchen Database Optimization
-- Recommended indexes for improved query performance

USE ghost_kitchen;

-- 1. Optimization for Orders Page (Filtering and Sorting)
CREATE INDEX idx_order_status_branch ON `Order`(status, branch_id);
CREATE INDEX idx_order_placed_status ON `Order`(placed_at, status);

-- 2. Optimization for Menu Search
CREATE INDEX idx_menuitem_name_avail ON Menu_Item(name, is_available);

-- 3. Optimization for Inventory Alerts
CREATE INDEX idx_inventory_alert_branch ON Inventory(alert_triggered, branch_id);

-- 4. Optimization for Analytics (Date-based queries)
CREATE INDEX idx_order_placed_date ON `Order`((DATE(placed_at)));

-- 5. Optimization for Joins in Reports
CREATE INDEX idx_branch_brand_id ON Branch(brand_id);
CREATE INDEX idx_menu_branch_id ON Menu(branch_id);
CREATE INDEX idx_menuitem_menu_id ON Menu_Item(menu_id);

-- 6. Optimization for Delivery Tracking
CREATE INDEX idx_delivery_status_assigned ON Delivery(status, assigned_at);

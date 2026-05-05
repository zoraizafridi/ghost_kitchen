USE ghost_kitchen;

-- ── 1. Permissions & Users ──────────────────────────────────────────────────
CREATE USER IF NOT EXISTS 'gk_admin'@'localhost' IDENTIFIED BY 'Adm!nStr0ng#2024';
GRANT ALL PRIVILEGES ON ghost_kitchen.* TO 'gk_admin'@'localhost' WITH GRANT OPTION;

CREATE USER IF NOT EXISTS 'gk_app'@'localhost' IDENTIFIED BY 'AppUs3r#S3cur3!';
GRANT SELECT, INSERT, UPDATE, DELETE ON ghost_kitchen.* TO 'gk_app'@'localhost';
GRANT EXECUTE ON ghost_kitchen.* TO 'gk_app'@'localhost';

CREATE USER IF NOT EXISTS 'gk_report'@'localhost' IDENTIFIED BY 'R3p0rt#ReadOnly!';
GRANT SELECT  ON ghost_kitchen.* TO 'gk_report'@'localhost';
GRANT EXECUTE ON ghost_kitchen.* TO 'gk_report'@'localhost';

CREATE USER IF NOT EXISTS 'gk_courier'@'%' IDENTIFIED BY 'C0ur!erApp#2024';
GRANT SELECT ON ghost_kitchen.`Order`           TO 'gk_courier'@'%';
GRANT SELECT ON ghost_kitchen.Delivery          TO 'gk_courier'@'%';
GRANT SELECT ON ghost_kitchen.Customer          TO 'gk_courier'@'%';
GRANT SELECT ON ghost_kitchen.Customer_Address  TO 'gk_courier'@'%';
GRANT SELECT ON ghost_kitchen.Zone              TO 'gk_courier'@'%';
GRANT UPDATE ON ghost_kitchen.Delivery          TO 'gk_courier'@'%';
GRANT UPDATE ON ghost_kitchen.Courier           TO 'gk_courier'@'%';

CREATE USER IF NOT EXISTS 'gk_kitchen'@'localhost' IDENTIFIED BY 'K!tch3n#Staff24';
GRANT SELECT, UPDATE ON ghost_kitchen.`Order`           TO 'gk_kitchen'@'localhost';
GRANT SELECT, UPDATE ON ghost_kitchen.Order_Item        TO 'gk_kitchen'@'localhost';
GRANT SELECT, UPDATE ON ghost_kitchen.Inventory         TO 'gk_kitchen'@'localhost';
GRANT SELECT          ON ghost_kitchen.Menu_Item        TO 'gk_kitchen'@'localhost';
GRANT INSERT          ON ghost_kitchen.Stock_Transaction TO 'gk_kitchen'@'localhost';

FLUSH PRIVILEGES;

-- ── 2. Fulltext Indexes ──────────────────────────────────────────────────────
ALTER TABLE Menu_Item   ADD FULLTEXT INDEX ft_menuitem_search (name, description);
ALTER TABLE Customer    ADD FULLTEXT INDEX ft_customer_name   (full_name);
ALTER TABLE Supplier    ADD FULLTEXT INDEX ft_supplier_search (name, contact_person);
ALTER TABLE Feedback    ADD FULLTEXT INDEX ft_feedback_comment (comment);
ALTER TABLE Notification ADD FULLTEXT INDEX ft_notif_search   (title, message);

CREATE DATABASE ghost_kitchen;
USE ghost_kitchen;

CREATE TABLE Kitchen (
    kitchen_id   INT           AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(100)  NOT NULL,
    address      VARCHAR(255)  NOT NULL,
    city         VARCHAR(100)  NOT NULL,
    phone        VARCHAR(20)   NOT NULL UNIQUE,
    email        VARCHAR(150)  NOT NULL UNIQUE,
    status       ENUM('active','inactive') NOT NULL DEFAULT 'active',
    created_at   DATETIME      DEFAULT NOW()
);
CREATE TABLE Brand (
    brand_id     INT           AUTO_INCREMENT PRIMARY KEY,
    kitchen_id   INT           NOT NULL,
    name         VARCHAR(100)  NOT NULL,
    logo_url     VARCHAR(255),
    cuisine_type VARCHAR(100)  NOT NULL,
    status       ENUM('active','inactive') NOT NULL DEFAULT 'active',
    created_at   DATETIME      DEFAULT NOW(),
    CONSTRAINT fk_brand_kitchen FOREIGN KEY (kitchen_id) REFERENCES Kitchen(kitchen_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Branch (
    branch_id    INT           AUTO_INCREMENT PRIMARY KEY,
    brand_id     INT           NOT NULL,
    kitchen_id   INT           NOT NULL,
    name         VARCHAR(100)  NOT NULL,
    address      VARCHAR(255)  NOT NULL,
    phone        VARCHAR(20)   NOT NULL,
    opening_time TIME          NOT NULL,
    closing_time TIME          NOT NULL,
    status       ENUM('open','closed','suspended') NOT NULL DEFAULT 'open',
    created_at   DATETIME      DEFAULT NOW(),
    CONSTRAINT fk_branch_brand   FOREIGN KEY (brand_id)   REFERENCES Brand(brand_id)     ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_branch_kitchen FOREIGN KEY (kitchen_id) REFERENCES Kitchen(kitchen_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Zone (
    zone_id      INT           AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(100)  NOT NULL,
    city         VARCHAR(100)  NOT NULL,
    postal_codes TEXT,
    delivery_fee DECIMAL(8,2)  NOT NULL DEFAULT 0.00
);
CREATE TABLE Branch_Zone (
    branch_zone_id INT         AUTO_INCREMENT PRIMARY KEY,
    branch_id      INT         NOT NULL,
    zone_id        INT         NOT NULL,
    is_active      BOOLEAN     NOT NULL DEFAULT TRUE,
    CONSTRAINT fk_bz_branch FOREIGN KEY (branch_id) REFERENCES Branch(branch_id) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_bz_zone   FOREIGN KEY (zone_id)   REFERENCES Zone(zone_id)     ON UPDATE CASCADE ON DELETE CASCADE
);
CREATE TABLE Role (
    role_id     INT          AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(50)  NOT NULL UNIQUE,
    description TEXT
);
CREATE TABLE Permission (
    permission_id INT          AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL UNIQUE,
    description   TEXT
);
CREATE TABLE Role_Permission (
    role_id       INT NOT NULL,
    permission_id INT NOT NULL,
    PRIMARY KEY (role_id, permission_id),
    CONSTRAINT fk_roleperm_role       FOREIGN KEY (role_id)       REFERENCES Role(role_id)             ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_roleperm_permission FOREIGN KEY (permission_id) REFERENCES Permission(permission_id) ON UPDATE CASCADE ON DELETE CASCADE
);
CREATE TABLE User (
    user_id       INT           AUTO_INCREMENT PRIMARY KEY,
    branch_id     INT,
    full_name     VARCHAR(150)  NOT NULL,
    email         VARCHAR(150)  NOT NULL UNIQUE,
    phone         VARCHAR(20)   NOT NULL UNIQUE,
    password_hash VARCHAR(255)  NOT NULL,
    is_active     BOOLEAN       NOT NULL DEFAULT TRUE,
    created_at    DATETIME      DEFAULT NOW(),
    updated_at    DATETIME      DEFAULT NOW() ON UPDATE NOW(),
    CONSTRAINT fk_user_branch FOREIGN KEY (branch_id) REFERENCES Branch(branch_id) ON UPDATE CASCADE ON DELETE SET NULL
);
CREATE TABLE User_Role_Map (
    user_id     INT      NOT NULL,
    role_id     INT      NOT NULL,
    assigned_at DATETIME DEFAULT NOW(),
    PRIMARY KEY (user_id, role_id),
    CONSTRAINT fk_userrolemap_user FOREIGN KEY (user_id) REFERENCES User(user_id) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_userrolemap_role FOREIGN KEY (role_id) REFERENCES Role(role_id) ON UPDATE CASCADE ON DELETE CASCADE
);
CREATE TABLE Customer (
    customer_id        INT           AUTO_INCREMENT PRIMARY KEY,
    full_name          VARCHAR(150)  NOT NULL,
    email              VARCHAR(150)  NOT NULL UNIQUE,
    phone              VARCHAR(20)   NOT NULL UNIQUE,
    password_hash      VARCHAR(255)  NOT NULL,
    date_of_birth      DATE,
    is_active          BOOLEAN       NOT NULL DEFAULT TRUE,
    created_at         DATETIME      DEFAULT NOW(),
    points_balance     INT           NOT NULL DEFAULT 0,
    total_earned       INT           NOT NULL DEFAULT 0,
    total_redeemed     INT           NOT NULL DEFAULT 0,
    loyalty_updated_at DATETIME
);
CREATE TABLE Customer_Address (
    address_id  INT           AUTO_INCREMENT PRIMARY KEY,
    customer_id INT           NOT NULL,
    label       VARCHAR(50)   NOT NULL,
    street      VARCHAR(255)  NOT NULL,
    area        VARCHAR(100)  NOT NULL,
    city        VARCHAR(100)  NOT NULL,
    zone_id     INT           NOT NULL,
    is_default  BOOLEAN       NOT NULL DEFAULT FALSE,
    CONSTRAINT fk_custaddr_customer FOREIGN KEY (customer_id) REFERENCES Customer(customer_id) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_custaddr_zone     FOREIGN KEY (zone_id)     REFERENCES Zone(zone_id)         ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Category (
    category_id  INT          AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    description  TEXT,
    sort_order   INT          DEFAULT 0
);
CREATE TABLE Menu (
    menu_id      INT          AUTO_INCREMENT PRIMARY KEY,
    branch_id    INT          NOT NULL,
    name         VARCHAR(150) NOT NULL,
    description  TEXT,
    start_date   DATE,
    end_date     DATE,
    status       ENUM('active','inactive','draft') NOT NULL DEFAULT 'draft',
    CONSTRAINT fk_menu_branch FOREIGN KEY (branch_id) REFERENCES Branch(branch_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Menu_Slot (
    menu_id     INT          NOT NULL,
    day_of_week ENUM('Mon','Tue','Wed','Thu','Fri','Sat','Sun') NOT NULL,
    avail_from  TIME         NOT NULL,
    avail_to    TIME         NOT NULL,
    PRIMARY KEY (menu_id, day_of_week),
    CONSTRAINT fk_menuslot_menu FOREIGN KEY (menu_id) REFERENCES Menu(menu_id) ON UPDATE CASCADE ON DELETE CASCADE
);
CREATE TABLE Menu_Item (
    item_id       INT           AUTO_INCREMENT PRIMARY KEY,
    menu_id       INT           NOT NULL,
    category_id   INT           NOT NULL,
    name          VARCHAR(150)  NOT NULL,
    description   TEXT,
    price         DECIMAL(8,2)  NOT NULL,
    image_url     VARCHAR(255),
    prep_time_min INT           NOT NULL DEFAULT 0,
    is_available  BOOLEAN       NOT NULL DEFAULT TRUE,
    status        ENUM('active','inactive') NOT NULL DEFAULT 'active',
    CONSTRAINT fk_menuitem_menu     FOREIGN KEY (menu_id)     REFERENCES Menu(menu_id)         ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_menuitem_category FOREIGN KEY (category_id) REFERENCES Category(category_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Item_Customization_Option (
    option_id    INT          AUTO_INCREMENT PRIMARY KEY,
    item_id      INT          NOT NULL,
    name         VARCHAR(100) NOT NULL,
    extra_price  DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    is_available BOOLEAN      NOT NULL DEFAULT TRUE,
	CONSTRAINT fk_itemopt_menuitem FOREIGN KEY (item_id) REFERENCES Menu_Item(item_id) ON UPDATE CASCADE ON DELETE CASCADE
);
CREATE TABLE Ingredient (
    ingredient_id INT          AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(150) NOT NULL UNIQUE,
    unit          VARCHAR(30)  NOT NULL,
    description   TEXT
);
CREATE TABLE Recipe (
    item_id         INT           NOT NULL,
    ingredient_id   INT           NOT NULL,
    quantity_needed DECIMAL(10,3) NOT NULL,
    PRIMARY KEY (item_id, ingredient_id),
    CONSTRAINT fk_recipe_item       FOREIGN KEY (item_id)       REFERENCES Menu_Item(item_id)        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_recipe_ingredient FOREIGN KEY (ingredient_id) REFERENCES Ingredient(ingredient_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Inventory (
    inventory_id      INT           AUTO_INCREMENT PRIMARY KEY,
    branch_id         INT           NOT NULL,
    ingredient_id     INT           NOT NULL,
    quantity_on_hand  DECIMAL(10,3) NOT NULL DEFAULT 0,
    reorder_level     DECIMAL(10,3) NOT NULL DEFAULT 0,
    reorder_quantity  DECIMAL(10,3) NOT NULL DEFAULT 0,
    updated_at        DATETIME      DEFAULT NOW() ON UPDATE NOW(),
    alert_triggered   BOOLEAN       NOT NULL DEFAULT FALSE,
    qty_at_alert      DECIMAL(10,3),
    alert_resolved    BOOLEAN       NOT NULL DEFAULT FALSE,
    alerted_at        DATETIME,
    alert_resolved_at DATETIME,
    CONSTRAINT fk_inventory_branch     FOREIGN KEY (branch_id)     REFERENCES Branch(branch_id)         ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_inventory_ingredient FOREIGN KEY (ingredient_id) REFERENCES Ingredient(ingredient_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Stock_Transaction (
    txn_id       INT           AUTO_INCREMENT PRIMARY KEY,
    inventory_id INT           NOT NULL,
    txn_type     ENUM('IN','OUT','ADJUSTMENT') NOT NULL,
    quantity     DECIMAL(10,3) NOT NULL,
    reference_id INT,
    note         TEXT,
    created_at   DATETIME      DEFAULT NOW(),
    CONSTRAINT fk_stocktxn_inventory FOREIGN KEY (inventory_id) REFERENCES Inventory(inventory_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Supplier (
    supplier_id    INT          AUTO_INCREMENT PRIMARY KEY,
    name           VARCHAR(150) NOT NULL,
    contact_person VARCHAR(150),
    phone          VARCHAR(20)  NOT NULL,
    email          VARCHAR(150),
    address        VARCHAR(255),
    is_active      BOOLEAN      NOT NULL DEFAULT TRUE
);
CREATE TABLE Supplier_Price (
    price_id       INT          AUTO_INCREMENT PRIMARY KEY,
    supplier_id    INT          NOT NULL,
    ingredient_id  INT          NOT NULL,
    unit_cost      DECIMAL(8,2) NOT NULL,
    updated_at     DATETIME     DEFAULT NOW() ON UPDATE NOW(),
    CONSTRAINT fk_sp_supplier   FOREIGN KEY (supplier_id)   REFERENCES Supplier(supplier_id)   ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_sp_ingredient FOREIGN KEY (ingredient_id) REFERENCES Ingredient(ingredient_id) ON UPDATE CASCADE ON DELETE CASCADE,
    UNIQUE KEY unique_supplier_ingredient (supplier_id, ingredient_id)
);
CREATE TABLE Purchase_Order (
    po_id       INT           AUTO_INCREMENT PRIMARY KEY,
    branch_id   INT           NOT NULL,
    supplier_id INT           NOT NULL,
    status      ENUM('draft','sent','received','cancelled') NOT NULL DEFAULT 'draft',
    total_cost  DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    ordered_at  DATETIME      DEFAULT NOW(),
    received_at DATETIME,
    notes       TEXT,
    CONSTRAINT fk_po_branch   FOREIGN KEY (branch_id)   REFERENCES Branch(branch_id)     ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_po_supplier FOREIGN KEY (supplier_id) REFERENCES Supplier(supplier_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Purchase_Order_Item (
    po_item_id        INT           AUTO_INCREMENT PRIMARY KEY,
    po_id             INT           NOT NULL,
    ingredient_id     INT           NOT NULL,
    quantity_ordered  DECIMAL(10,3) NOT NULL,
    unit_cost         DECIMAL(8,2)  NOT NULL,
    quantity_received DECIMAL(10,3),
    CONSTRAINT fk_poitem_po         FOREIGN KEY (po_id)         REFERENCES Purchase_Order(po_id)     ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_poitem_ingredient FOREIGN KEY (ingredient_id) REFERENCES Ingredient(ingredient_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Promo_Code (
    promo_id       INT          AUTO_INCREMENT PRIMARY KEY,
    code           VARCHAR(50)  NOT NULL UNIQUE,
    discount_type  ENUM('percentage','fixed_amount') NOT NULL,
    discount_value DECIMAL(8,2) NOT NULL,
    min_order_amt  DECIMAL(8,2) NOT NULL DEFAULT 0,
    max_uses       INT,
    used_count     INT          NOT NULL DEFAULT 0,
    start_date     DATETIME     NOT NULL,
    end_date       DATETIME     NOT NULL,
    is_active      BOOLEAN      NOT NULL DEFAULT TRUE
);
CREATE TABLE `Order` (
    order_id     INT           AUTO_INCREMENT PRIMARY KEY,
    customer_id  INT           NOT NULL,
    branch_id    INT           NOT NULL,
    address_id   INT           NOT NULL,
    promo_id     INT,
    status       ENUM('pending','confirmed','preparing','ready','out_for_delivery','delivered','cancelled') NOT NULL DEFAULT 'pending',
    subtotal     DECIMAL(10,2) NOT NULL,
    discount_amt DECIMAL(8,2)  NOT NULL DEFAULT 0,
    delivery_fee DECIMAL(8,2)  NOT NULL DEFAULT 0,
    total_amount DECIMAL(10,2) NOT NULL,
    placed_at    DATETIME      DEFAULT NOW(),
    updated_at   DATETIME      DEFAULT NOW() ON UPDATE NOW(),
    notes        TEXT,
    CONSTRAINT fk_order_customer FOREIGN KEY (customer_id) REFERENCES Customer(customer_id)        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_order_branch   FOREIGN KEY (branch_id)   REFERENCES Branch(branch_id)            ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_order_address  FOREIGN KEY (address_id)  REFERENCES Customer_Address(address_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_order_promo    FOREIGN KEY (promo_id)    REFERENCES Promo_Code(promo_id)          ON UPDATE CASCADE ON DELETE SET NULL
);
CREATE TABLE Order_Item (
    order_item_id       INT          AUTO_INCREMENT PRIMARY KEY,
    order_id            INT          NOT NULL,
    item_id             INT          NOT NULL,
    quantity            INT          NOT NULL DEFAULT 1,
    unit_price          DECIMAL(8,2) NOT NULL,
    subtotal            DECIMAL(8,2) NOT NULL,
    selected_options    JSON,
    options_extra_total DECIMAL(8,2) NOT NULL DEFAULT 0,
    CONSTRAINT fk_orderitem_order    FOREIGN KEY (order_id) REFERENCES `Order`(order_id)  ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_orderitem_menuitem FOREIGN KEY (item_id)  REFERENCES Menu_Item(item_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Payment (
    payment_id      INT           AUTO_INCREMENT PRIMARY KEY,
    order_id        INT           NOT NULL UNIQUE,
    method          ENUM('cash','card','wallet','online') NOT NULL,
    amount          DECIMAL(10,2) NOT NULL,
    status          ENUM('pending','completed','failed','refunded') NOT NULL DEFAULT 'pending',
    transaction_ref VARCHAR(100),
    paid_at         DATETIME,
    CONSTRAINT fk_payment_order FOREIGN KEY (order_id) REFERENCES `Order`(order_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Refund (
    refund_id    INT           AUTO_INCREMENT PRIMARY KEY,
    payment_id   INT           NOT NULL,
    amount       DECIMAL(10,2) NOT NULL,
    reason       TEXT          NOT NULL,
    status       ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',
    initiated_by INT           NOT NULL,
    created_at   DATETIME      DEFAULT NOW(),
    resolved_at  DATETIME,
    CONSTRAINT fk_refund_payment FOREIGN KEY (payment_id)   REFERENCES Payment(payment_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_refund_user    FOREIGN KEY (initiated_by) REFERENCES User(user_id)        ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Courier (
    courier_id    INT          AUTO_INCREMENT PRIMARY KEY,
    user_id       INT          NOT NULL UNIQUE,
    vehicle_type  ENUM('bike','car','bicycle') NOT NULL,
    license_plate VARCHAR(20)  NOT NULL UNIQUE,
    is_available  BOOLEAN      NOT NULL DEFAULT TRUE,
    rating        DECIMAL(3,2) NOT NULL DEFAULT 0.00,
    joined_at     DATETIME     DEFAULT NOW(),
    CONSTRAINT fk_courier_user FOREIGN KEY (user_id) REFERENCES User(user_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Courier_Zone (
    cz_id       INT      AUTO_INCREMENT PRIMARY KEY,
    courier_id  INT      NOT NULL,
    zone_id     INT      NOT NULL,
    assigned_at DATETIME DEFAULT NOW(),
    CONSTRAINT fk_courierzone_courier FOREIGN KEY (courier_id) REFERENCES Courier(courier_id) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_courierzone_zone    FOREIGN KEY (zone_id)    REFERENCES Zone(zone_id)        ON UPDATE CASCADE ON DELETE CASCADE
);
CREATE TABLE Delivery (
    delivery_id    INT      AUTO_INCREMENT PRIMARY KEY,
    order_id       INT      NOT NULL UNIQUE,
    courier_id     INT      NOT NULL,
    status         ENUM('assigned','picked_up','delivered','failed') NOT NULL DEFAULT 'assigned',
    assigned_at    DATETIME DEFAULT NOW(),
    picked_up_at   DATETIME,
    delivered_at   DATETIME,
    delivery_notes TEXT,
    CONSTRAINT fk_delivery_order   FOREIGN KEY (order_id)   REFERENCES `Order`(order_id)   ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_delivery_courier FOREIGN KEY (courier_id) REFERENCES Courier(courier_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Feedback (
    feedback_id     INT      AUTO_INCREMENT PRIMARY KEY,
    order_id        INT      NOT NULL UNIQUE,
    customer_id     INT      NOT NULL,
    food_rating     TINYINT  NOT NULL,
    delivery_rating TINYINT  NOT NULL,
    comment         TEXT,
    submitted_at    DATETIME DEFAULT NOW(),
    CONSTRAINT fk_feedback_order    FOREIGN KEY (order_id)    REFERENCES `Order`(order_id)     ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_feedback_customer FOREIGN KEY (customer_id) REFERENCES Customer(customer_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Notification (
    notif_id       INT          AUTO_INCREMENT PRIMARY KEY,
    recipient_type ENUM('user','customer') NOT NULL,
    recipient_id   INT          NOT NULL,
    title          VARCHAR(150) NOT NULL,
    message        TEXT         NOT NULL,
    channel        ENUM('push','email','sms','in_app') NOT NULL,
    is_read        BOOLEAN      NOT NULL DEFAULT FALSE,
    sent_at        DATETIME     DEFAULT NOW()
);
CREATE TABLE Staff_Schedule (
    assignment_id INT          AUTO_INCREMENT PRIMARY KEY,
    branch_id     INT          NOT NULL,
    user_id       INT          NOT NULL,
    shift_name    VARCHAR(100) NOT NULL,
    start_time    TIME         NOT NULL,
    end_time      TIME         NOT NULL,
    date          DATE         NOT NULL,
    status        ENUM('scheduled','completed','absent') NOT NULL DEFAULT 'scheduled',
    notes         TEXT,
    CONSTRAINT fk_staffsched_branch FOREIGN KEY (branch_id) REFERENCES Branch(branch_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_staffsched_user   FOREIGN KEY (user_id)   REFERENCES User(user_id)     ON UPDATE CASCADE ON DELETE RESTRICT
);
CREATE TABLE Performance_Metrics (
    metric_id         INT           AUTO_INCREMENT PRIMARY KEY,
    branch_id         INT,
    courier_id        INT,
    metric_date       DATE          NOT NULL,
    total_orders      INT           NOT NULL DEFAULT 0,
    completed_orders  INT           NOT NULL DEFAULT 0,
    cancelled_orders  INT           NOT NULL DEFAULT 0,
    total_revenue     DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    total_po_expense  DECIMAL(12,2) NOT NULL DEFAULT 0.00,  
    total_expense     DECIMAL(12,2) NOT NULL DEFAULT 0.00,  
    net_revenue       DECIMAL(12,2) NOT NULL DEFAULT 0.00,  
    avg_prep_time_min DECIMAL(6,2)  NOT NULL DEFAULT 0.00,
    avg_delivery_min  DECIMAL(6,2)  NOT NULL DEFAULT 0.00,
    avg_rating        DECIMAL(3,2)  NOT NULL DEFAULT 0.00,
    created_at        DATETIME      DEFAULT NOW(),
    CONSTRAINT fk_metrics_branch  FOREIGN KEY (branch_id)  REFERENCES Branch(branch_id)   ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT fk_metrics_courier FOREIGN KEY (courier_id) REFERENCES Courier(courier_id) ON UPDATE CASCADE ON DELETE SET NULL
);
CREATE TABLE Expense (
    expense_id   INT           AUTO_INCREMENT PRIMARY KEY,
    branch_id    INT           NOT NULL,
    expense_type ENUM('salary','overhead','maintenance','utilities','other') NOT NULL,
    amount       DECIMAL(12,2) NOT NULL,
    description  TEXT,
    expense_date DATE          NOT NULL DEFAULT (CURRENT_DATE),
    created_by   INT,                         -- user_id of who logged it
    created_at   DATETIME      DEFAULT NOW(),
    CONSTRAINT fk_expense_branch FOREIGN KEY (branch_id)   REFERENCES Branch(branch_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_expense_user   FOREIGN KEY (created_by)  REFERENCES User(user_id)     ON UPDATE CASCADE ON DELETE SET NULL,
    INDEX idx_expense_branch ON Expense(branch_id),
    INDEX idx_expense_date   ON Expense(expense_date)
);

CREATE INDEX idx_brand_kitchen        ON Brand(kitchen_id);
CREATE INDEX idx_branch_brand         ON Branch(brand_id);
CREATE INDEX idx_branch_kitchen       ON Branch(kitchen_id);
CREATE INDEX idx_branch_status        ON Branch(status);
CREATE INDEX idx_zone_city            ON Zone(city);
CREATE INDEX idx_branchzone_branch    ON Branch_Zone(branch_id);
CREATE INDEX idx_branchzone_zone      ON Branch_Zone(zone_id);
CREATE INDEX idx_user_branch          ON User(branch_id);
CREATE INDEX idx_user_email           ON User(email);
CREATE INDEX idx_user_active          ON User(is_active);
CREATE INDEX idx_roleperm_role        ON Role_Permission(role_id);
CREATE INDEX idx_roleperm_perm        ON Role_Permission(permission_id);
CREATE INDEX idx_userole_user         ON User_Role_Map(user_id);
CREATE INDEX idx_userole_role         ON User_Role_Map(role_id);
CREATE INDEX idx_customer_email       ON Customer(email);
CREATE INDEX idx_customer_phone       ON Customer(phone);
CREATE INDEX idx_customer_active      ON Customer(is_active);
CREATE INDEX idx_custaddr_customer    ON Customer_Address(customer_id);
CREATE INDEX idx_custaddr_zone        ON Customer_Address(zone_id);
CREATE INDEX idx_custaddr_default     ON Customer_Address(is_default);
CREATE INDEX idx_menu_branch          ON Menu(branch_id);
CREATE INDEX idx_menu_status          ON Menu(status);
CREATE INDEX idx_menu_day             ON Menu(day_of_week);
CREATE INDEX idx_menuslot_menu        ON Menu_Slot(menu_id);
CREATE INDEX idx_menuitem_menu        ON Menu_Item(menu_id);
CREATE INDEX idx_menuitem_category    ON Menu_Item(category_id);
CREATE INDEX idx_menuitem_available   ON Menu_Item(is_available);
CREATE INDEX idx_menuitem_status      ON Menu_Item(status);
CREATE INDEX idx_itemopt_item         ON Item_Customization_Option(item_id);
CREATE INDEX idx_itemopt_available    ON Item_Customization_Option(is_available);
CREATE INDEX idx_recipe_item          ON Recipe(item_id);
CREATE INDEX idx_recipe_ingredient    ON Recipe(ingredient_id);
CREATE INDEX idx_inventory_branch     ON Inventory(branch_id);
CREATE INDEX idx_inventory_ingredient ON Inventory(ingredient_id);
CREATE INDEX idx_inventory_alert      ON Inventory(alert_triggered);
CREATE INDEX idx_stocktxn_inventory   ON Stock_Transaction(inventory_id);
CREATE INDEX idx_stocktxn_type        ON Stock_Transaction(txn_type);
CREATE INDEX idx_stocktxn_created     ON Stock_Transaction(created_at);
CREATE INDEX idx_supplier_active      ON Supplier(is_active);
CREATE INDEX idx_po_branch            ON Purchase_Order(branch_id);
CREATE INDEX idx_po_supplier          ON Purchase_Order(supplier_id);
CREATE INDEX idx_po_status            ON Purchase_Order(status);
CREATE INDEX idx_poitem_po            ON Purchase_Order_Item(po_id);
CREATE INDEX idx_poitem_ingredient    ON Purchase_Order_Item(ingredient_id);
CREATE INDEX idx_promo_code           ON Promo_Code(code);
CREATE INDEX idx_promo_active         ON Promo_Code(is_active);
CREATE INDEX idx_promo_dates          ON Promo_Code(start_date, end_date);
CREATE INDEX idx_order_customer       ON `Order`(customer_id);
CREATE INDEX idx_order_branch         ON `Order`(branch_id);
CREATE INDEX idx_order_status         ON `Order`(status);
CREATE INDEX idx_order_placed         ON `Order`(placed_at);
CREATE INDEX idx_orderitem_order      ON Order_Item(order_id);
CREATE INDEX idx_orderitem_item       ON Order_Item(item_id);
CREATE INDEX idx_payment_order        ON Payment(order_id);
CREATE INDEX idx_payment_status       ON Payment(status);
CREATE INDEX idx_payment_method       ON Payment(method);
CREATE INDEX idx_refund_payment       ON Refund(payment_id);
CREATE INDEX idx_refund_status        ON Refund(status);
CREATE INDEX idx_refund_initiator     ON Refund(initiated_by);
CREATE INDEX idx_courier_user         ON Courier(user_id);
CREATE INDEX idx_courier_available    ON Courier(is_available);
CREATE INDEX idx_courierzone_courier  ON Courier_Zone(courier_id);
CREATE INDEX idx_courierzone_zone     ON Courier_Zone(zone_id);
CREATE INDEX idx_delivery_order       ON Delivery(order_id);
CREATE INDEX idx_delivery_courier     ON Delivery(courier_id);
CREATE INDEX idx_delivery_status      ON Delivery(status);
CREATE INDEX idx_feedback_order       ON Feedback(order_id);
CREATE INDEX idx_feedback_customer    ON Feedback(customer_id);
CREATE INDEX idx_feedback_food        ON Feedback(food_rating);
CREATE INDEX idx_feedback_delivery    ON Feedback(delivery_rating);
CREATE INDEX idx_notif_recipient      ON Notification(recipient_type, recipient_id);
CREATE INDEX idx_notif_channel        ON Notification(channel);
CREATE INDEX idx_notif_read           ON Notification(is_read);
CREATE INDEX idx_notif_sent           ON Notification(sent_at);
CREATE INDEX idx_staffsched_branch    ON Staff_Schedule(branch_id);
CREATE INDEX idx_staffsched_user      ON Staff_Schedule(user_id);
CREATE INDEX idx_staffsched_date      ON Staff_Schedule(date);
CREATE INDEX idx_staffsched_status    ON Staff_Schedule(status);
CREATE INDEX idx_metrics_branch       ON Performance_Metrics(branch_id);
CREATE INDEX idx_metrics_courier      ON Performance_Metrics(courier_id);
CREATE INDEX idx_metrics_date         ON Performance_Metrics(metric_date);
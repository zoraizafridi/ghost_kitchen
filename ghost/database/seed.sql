USE ghost_kitchen;

-- ============================================================
-- ITEM ID REFERENCE MAP (counted from Menu_Item inserts)
-- Menu 1  BH Clifton All-Day        : items   1–10
-- Menu 2  BH Clifton Breakfast      : items  11–15
-- Menu 3  BH Gulshan All-Day        : items  16–21
-- Menu 4  BH DHA Karachi            : items  22–26
-- Menu 5  PP Saddar                 : items  27–36
-- Menu 6  PP North Nazimabad        : items  37–41
-- Menu 7  Dessert Lab Clifton       : items  42–49
-- Menu 8  DF Gulberg                : items  50–63
-- Menu 9  DF Gulberg Sehri (inactive, NO items inserted)
-- Menu 10 DF DHA Lahore             : items  64–69
-- Menu 11 DF Johar Town             : items  70–74
-- Menu 12 Sushi Spot MM Alam        : items  75–83
-- Menu 13 Noodle Republic           : items  84–90
-- Menu 14 Wrap & Roll F-7           : items  91–98
-- Menu 15 Wrap & Roll F-10          : items  99–103
-- Menu 16 Grill Station E-11        : items 104–110
-- Menu 17 Seafood Harbour           : items 111–118
-- Menu 18 BH Boat Basin             : items 119–123
-- Menu 19 DF Bahria                 : items 124–129
-- Menu 20 PP Sadiqabad              : items 130–134
-- ============================================================

--  1. KITCHEN
INSERT INTO Kitchen (name, address, city, phone, email, status) VALUES
('Central Ghost Kitchen',  '12 Industrial Ave, Block 4',       'Karachi',    '+92-21-11100001', 'central@ghostkitchen.pk',  'active'),
('North Hub Kitchen',      '88 Gulberg Road, Sector B',         'Lahore',     '+92-42-11100002', 'northhub@ghostkitchen.pk', 'active'),
('Capital Kitchen',        '5 Blue Area, Sector G-6',           'Islamabad',  '+92-51-11100003', 'capital@ghostkitchen.pk',  'active'),
('Harbour Kitchen',        '33 Clifton Block 8, Boat Basin',    'Karachi',    '+92-21-11100004', 'harbour@ghostkitchen.pk',  'active'),
('Twin City Kitchen',      '22 Bahria Phase 4, Main Boulevard', 'Rawalpindi', '+92-51-11100005', 'twincity@ghostkitchen.pk', 'active');

--  2. BRAND
INSERT INTO Brand (kitchen_id, name, logo_url, cuisine_type, status) VALUES
(1, 'Burger House',    '/logos/burger_house.png',    'American',  'active'),
(1, 'Pizza Planet',    '/logos/pizza_planet.png',    'Italian',   'active'),
(1, 'The Dessert Lab', '/logos/dessert_lab.png',     'Desserts',  'active'),
(2, 'Desi Flames',     '/logos/desi_flames.png',     'Pakistani', 'active'),
(2, 'Sushi Spot',      '/logos/sushi_spot.png',      'Japanese',  'active'),
(2, 'Noodle Republic', '/logos/noodle_republic.png', 'Chinese',   'active'),
(3, 'Wrap & Roll',     '/logos/wrap_roll.png',       'Mexican',   'active'),
(3, 'Grill Station',   '/logos/grill_station.png',   'BBQ/Grill', 'active'),
(4, 'Seafood Harbour', '/logos/seafood_harbour.png', 'Seafood',   'active'),
(4, 'Burger House',    '/logos/burger_house.png',    'American',  'active'),
(5, 'Desi Flames',     '/logos/desi_flames.png',     'Pakistani', 'active'),
(5, 'Pizza Planet',    '/logos/pizza_planet.png',    'Italian',   'active');

--  3. BRANCH
INSERT INTO Branch (brand_id, kitchen_id, name, address, phone, opening_time, closing_time, status) VALUES
(1,  1, 'Burger House Clifton',       '23 Clifton Block 5, Karachi',          '+92-21-30001001', '09:00:00', '23:00:00', 'open'),
(1,  1, 'Burger House Gulshan',       '14 Gulshan-e-Iqbal Block 13, Karachi', '+92-21-30001002', '10:00:00', '23:00:00', 'open'),
(1,  1, 'Burger House DHA Karachi',   '7 DHA Phase 6, Shahbaz Commercial',    '+92-21-30001003', '10:00:00', '00:00:00', 'open'),
(2,  1, 'Pizza Planet Saddar',        '7 Saddar Main Street, Karachi',        '+92-21-30002001', '11:00:00', '23:30:00', 'open'),
(2,  1, 'Pizza Planet North Nazimabad','3 North Nazimabad Block H, Karachi',  '+92-21-30002002', '11:00:00', '23:00:00', 'open'),
(3,  1, 'Dessert Lab Clifton',        '18 Clifton Block 9, Karachi',          '+92-21-30003001', '13:00:00', '01:00:00', 'open'),
(4,  2, 'Desi Flames Gulberg',        '88 Main Gulberg III, Lahore',          '+92-42-30004001', '08:00:00', '23:30:00', 'open'),
(4,  2, 'Desi Flames DHA Lahore',     '12 DHA Phase 5, Lahore',               '+92-42-30004002', '09:00:00', '23:00:00', 'open'),
(4,  2, 'Desi Flames Johar Town',     '44 Johar Town Block D, Lahore',        '+92-42-30004003', '08:30:00', '23:00:00', 'open'),
(5,  2, 'Sushi Spot MM Alam',         '55 MM Alam Road, Lahore',              '+92-42-30005001', '12:00:00', '23:00:00', 'open'),
(6,  2, 'Noodle Republic Gulberg',    '22 Liberty Market, Gulberg, Lahore',   '+92-42-30006001', '11:00:00', '23:00:00', 'open'),
(7,  3, 'Wrap & Roll F-7',            'F-7 Markaz, Islamabad',                '+92-51-30007001', '10:00:00', '22:30:00', 'open'),
(7,  3, 'Wrap & Roll F-10',           'F-10 Markaz, Islamabad',               '+92-51-30007002', '10:00:00', '22:00:00', 'open'),
(8,  3, 'Grill Station E-11',         'E-11 Markaz, Islamabad',               '+92-51-30008001', '12:00:00', '00:00:00', 'open'),
(9,  4, 'Seafood Harbour Boat Basin', '2 Boat Basin, Clifton, Karachi',       '+92-21-30009001', '12:00:00', '00:00:00', 'open'),
(10, 4, 'Burger House Boat Basin',    '19 Boat Basin Block 6, Karachi',       '+92-21-30010001', '10:00:00', '23:30:00', 'open'),
(11, 5, 'Desi Flames Bahria',         '44 Bahria Town Phase 4, Rawalpindi',   '+92-51-30011001', '09:00:00', '23:00:00', 'open'),
(12, 5, 'Pizza Planet Sadiqabad',     '11 Sadiqabad, Rawalpindi',             '+92-51-30012001', '11:00:00', '23:00:00', 'open');

--  4. ZONE
INSERT INTO Zone (name, city, postal_codes, delivery_fee) VALUES
('Clifton',           'Karachi',    '75600,75601,75602', 50.00),
('Gulshan-e-Iqbal',   'Karachi',    '75300,75301,75302', 60.00),
('Saddar',            'Karachi',    '74200,74201,74400', 55.00),
('DHA Karachi',       'Karachi',    '75500,75520',       65.00),
('North Nazimabad',   'Karachi',    '74700,74800',       65.00),
('Boat Basin',        'Karachi',    '75530,75600',       45.00),
('PECHS',             'Karachi',    '75400,75530',       60.00),
('Gulberg Lahore',    'Lahore',     '54000,54001',       45.00),
('DHA Lahore',        'Lahore',     '54810,54811,54820', 50.00),
('MM Alam Road',      'Lahore',     '54700,54710',       40.00),
('Johar Town',        'Lahore',     '54782,54792',       55.00),
('Liberty Market',    'Lahore',     '54600,54660',       45.00),
('F-7 Islamabad',     'Islamabad',  '44000,44010',       35.00),
('F-10 Islamabad',    'Islamabad',  '44100,44110',       35.00),
('E-11 Islamabad',    'Islamabad',  '44220,44230',       40.00),
('G-9 Islamabad',     'Islamabad',  '44040,44050',       40.00),
('Bahria Rawalpindi', 'Rawalpindi', '46220,46221',       45.00),
('Sadiqabad Rwp',     'Rawalpindi', '46000,46010',       50.00);

--  5. BRANCH_ZONE
INSERT INTO Branch_Zone (branch_id, zone_id, is_active) VALUES
(1,  1, TRUE), (1,  2, TRUE), (1,  6, TRUE),
(2,  2, TRUE), (2,  3, TRUE), (2,  5, TRUE),
(3,  4, TRUE), (3,  1, TRUE), (3,  7, TRUE),
(4,  3, TRUE), (4,  1, TRUE), (4,  7, TRUE),
(5,  5, TRUE), (5,  3, TRUE),
(6,  1, TRUE), (6,  6, TRUE), (6,  4, TRUE),
(7,  8, TRUE), (7, 10, TRUE), (7, 12, TRUE),
(8,  9, TRUE), (8, 10, TRUE),
(9, 11, TRUE), (9,  8, TRUE),
(10,10, TRUE), (10, 8, TRUE), (10, 9, TRUE),
(11,12, TRUE), (11, 8, TRUE),
(12,13, TRUE), (12,14, TRUE),
(13,14, TRUE), (13,15, TRUE), (13,16, TRUE),
(14,15, TRUE), (14,13, TRUE), (14,16, TRUE),
(15, 6, TRUE), (15, 1, TRUE), (15, 4, TRUE),
(16, 6, TRUE), (16, 1, TRUE),
(17,17, TRUE), (17,18, TRUE),
(18,18, TRUE), (18,17, TRUE);

--  6. ROLE
INSERT INTO Role (name, description) VALUES
('admin',        'Full system access across all kitchens and branches'),
('manager',      'Branch-level management: orders, staff, inventory, reports'),
('cashier',      'Order entry and payment processing'),
('courier',      'Delivery operations only'),
('kitchen_staff','Order preparation and item status updates');

--  7. PERMISSION
INSERT INTO Permission (name, description) VALUES
('view_orders',        'View all orders for assigned branch'),
('manage_orders',      'Create, update, and cancel orders'),
('manage_menu',        'Add, edit, and deactivate menu items'),
('manage_inventory',   'Update stock levels and resolve reorder alerts'),
('manage_staff',       'Create, schedule, and manage staff'),
('manage_users',       'Create and deactivate system users'),
('process_payments',   'Handle payments and initiate refunds'),
('view_reports',       'Access performance and analytics dashboards'),
('manage_couriers',    'Assign couriers to zones and deliveries'),
('system_admin',       'Full system configuration and global access'),
('update_order_status','Update preparation status of active orders'),
('view_inventory',     'Read-only access to inventory levels');

--  8. ROLE_PERMISSION
INSERT INTO Role_Permission (role_id, permission_id) VALUES
(1,1),(1,2),(1,3),(1,4),(1,5),(1,6),(1,7),(1,8),(1,9),(1,10),(1,11),(1,12),
(2,1),(2,2),(2,3),(2,4),(2,5),(2,7),(2,8),(2,9),(2,11),(2,12),
(3,1),(3,2),(3,7),
(4,1),
(5,1),(5,11),(5,12);

--  9. USER
INSERT INTO User (branch_id, full_name, email, phone, password_hash, is_active) VALUES
(NULL,'Super Admin',     'admin@ghostkitchen.pk',    '+92-300-0000001','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(1,   'Omar Farooq',     'omar.farooq@bh.pk',        '+92-300-0000002','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(1,   'Sara Malik',      'sara.malik@bh.pk',         '+92-300-0000003','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(2,   'Hassan Raza',     'hassan.raza@bh.pk',        '+92-300-0000004','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(2,   'Maryam Siddiqui', 'maryam.s@bh.pk',           '+92-300-0000005','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(3,   'Fahad Mirza',     'fahad.mirza@bh.pk',        '+92-300-0000006','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(4,   'Ayesha Noor',     'ayesha.noor@pp.pk',        '+92-300-0000007','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(4,   'Rahim Chaudhry',  'rahim.c@pp.pk',            '+92-300-0000008','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(5,   'Sana Javed',      'sana.javed@pp.pk',         '+92-300-0000009','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(6,   'Zara Hussain',    'zara.hussain@dl.pk',       '+92-300-0000010','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(7,   'Bilal Ahmed',     'bilal.ahmed@df.pk',        '+92-300-0000011','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(7,   'Nadia Khan',      'nadia.khan@df.pk',         '+92-300-0000012','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(8,   'Usman Tariq',     'usman.tariq@df.pk',        '+92-300-0000013','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(9,   'Rabia Malik',     'rabia.malik@df.pk',        '+92-300-0000014','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(10,  'Nadia Hussain',   'nadia.hussain@ss.pk',      '+92-300-0000015','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(11,  'Ali Rehman',      'ali.rehman@nr.pk',         '+92-300-0000016','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(12,  'Kamran Sheikh',   'kamran.sheikh@wr.pk',      '+92-300-0000017','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(13,  'Hira Baig',       'hira.baig@wr.pk',          '+92-300-0000018','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(14,  'Zubair Iqbal',    'zubair.iqbal@gs.pk',       '+92-300-0000019','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(15,  'Samina Qureshi',  'samina.q@sh.pk',           '+92-300-0000020','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(16,  'Adeel Butt',      'adeel.butt@bh.pk',         '+92-300-0000021','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(17,  'Tariq Mahmood',   'tariq.mahmood@df.pk',      '+92-300-0000022','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(18,  'Farah Nawaz',     'farah.nawaz@pp.pk',        '+92-300-0000023','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(1,   'Asif Memon',      'asif.memon@bh.pk',         '+92-300-0000024','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(4,   'Jawad Ghori',     'jawad.ghori@pp.pk',        '+92-300-0000025','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(7,   'Nasreen Bibi',    'nasreen.bibi@df.pk',       '+92-300-0000026','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(1,   'Rizwan Courier',  'rizwan.c@bh.pk',           '+92-300-0000027','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(2,   'Faisal Courier',  'faisal.c@bh.pk',           '+92-300-0000028','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(3,   'Junaid Courier',  'junaid.c@bh.pk',           '+92-300-0000029','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(7,   'Tariq Courier',   'tariq.c@df.pk',            '+92-300-0000030','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(8,   'Waseem Courier',  'waseem.c@df.pk',           '+92-300-0000031','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(12,  'Imran Courier',   'imran.c@wr.pk',            '+92-300-0000032','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(15,  'Salman Courier',  'salman.c@sh.pk',           '+92-300-0000033','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE),
(17,  'Kashif Courier',  'kashif.c@df.pk',           '+92-300-0000034','$2b$12$/2Y28HGOxVvcTQBmnXIrjO8.zRyt9xGt.b.r45khxCP.8tluQI14y',TRUE);

--  10. USER_ROLE_MAP
INSERT INTO User_Role_Map (user_id, role_id) VALUES
(1,1),(2,2),(3,3),(4,2),(5,3),(6,2),(7,2),(8,3),(9,2),(10,2),
(11,2),(12,3),(13,2),(14,3),(15,2),(16,2),(17,2),(18,3),(19,2),(20,2),
(21,2),(22,2),(23,3),(24,5),(25,5),(26,5),
(27,4),(28,4),(29,4),(30,4),(31,4),(32,4),(33,4),(34,4);

--  11. CUSTOMER
INSERT INTO Customer (full_name, email, phone, password_hash, date_of_birth, is_active, points_balance, total_earned, total_redeemed, loyalty_updated_at) VALUES
('Ahmed Siddiqui', 'ahmed.s@gmail.com',    '+92-311-1000001','$2b$12$custhash0000000000001','1995-03-12',TRUE, 250, 250,  0,NOW()),
('Fatima Zahra',   'fatima.z@gmail.com',   '+92-311-1000002','$2b$12$custhash0000000000002','1998-07-25',TRUE, 500, 600,100,NOW()),
('Hamza Qureshi',  'hamza.q@gmail.com',    '+92-311-1000003','$2b$12$custhash0000000000003','1993-01-05',TRUE,   0, 300,300,NOW()),
('Sana Baig',      'sana.b@gmail.com',     '+92-311-1000004','$2b$12$custhash0000000000004','2000-11-18',TRUE, 150, 150,  0,NOW()),
('Junaid Iqbal',   'junaid.i@gmail.com',   '+92-311-1000005','$2b$12$custhash0000000000005','1990-06-30',TRUE, 800, 900,100,NOW()),
('Maira Lodhi',    'maira.l@gmail.com',    '+92-311-1000006','$2b$12$custhash0000000000006','1997-04-14',TRUE,  50,  50,  0,NOW()),
('Saad Mirza',     'saad.m@gmail.com',     '+92-311-1000007','$2b$12$custhash0000000000007','1988-09-22',TRUE,1200,1400,200,NOW()),
('Hina Chaudhry',  'hina.c@gmail.com',     '+92-311-1000008','$2b$12$custhash0000000000008','2001-12-01',TRUE,   0, 100,100,NOW()),
('Asad Butt',      'asad.b@gmail.com',     '+92-311-1000009','$2b$12$custhash0000000000009','1996-08-07',TRUE, 320, 320,  0,NOW()),
('Noor Fatima',    'noor.f@gmail.com',     '+92-311-1000010','$2b$12$custhash0000000000010','1999-02-28',TRUE,  75,  75,  0,NOW()),
('Zain ul Abideen','zain.a@gmail.com',     '+92-311-1000011','$2b$12$custhash0000000000011','1994-05-17',TRUE, 450, 450,  0,NOW()),
('Amna Riaz',      'amna.r@gmail.com',     '+92-311-1000012','$2b$12$custhash0000000000012','2002-09-04',TRUE,  90,  90,  0,NOW()),
('Fawad Chaudhry', 'fawad.c@gmail.com',    '+92-311-1000013','$2b$12$custhash0000000000013','1991-03-30',TRUE,2200,2500,300,NOW()),
('Mehwish Hayat',  'mehwish.h@gmail.com',  '+92-311-1000014','$2b$12$custhash0000000000014','1997-01-06',TRUE, 600, 700,100,NOW()),
('Shahzaib Khan',  'shahzaib.k@gmail.com', '+92-311-1000015','$2b$12$custhash0000000000015','1989-11-22',TRUE,   0, 200,200,NOW()),
('Rubina Tariq',   'rubina.t@gmail.com',   '+92-311-1000016','$2b$12$custhash0000000000016','1992-04-03',TRUE, 120, 120,  0,NOW()),
('Omer Siddiqui',  'omer.s@gmail.com',     '+92-311-1000017','$2b$12$custhash0000000000017','1995-08-19',TRUE,  80,  80,  0,NOW()),
('Kiran Malik',    'kiran.m@gmail.com',    '+92-311-1000018','$2b$12$custhash0000000000018','1999-01-27',TRUE, 200, 350,150,NOW()),
('Bilal Rauf',     'bilal.r@gmail.com',    '+92-311-1000019','$2b$12$custhash0000000000019','1991-12-05',TRUE,  40,  40,  0,NOW()),
('Sadia Imran',    'sadia.i@gmail.com',    '+92-311-1000020','$2b$12$custhash0000000000020','1994-06-11',TRUE, 300, 400,100,NOW());

--  12. CUSTOMER_ADDRESS
-- address_id auto: 1..25
INSERT INTO Customer_Address (customer_id, label, street, area, city, zone_id, is_default) VALUES
(1,  'Home',   '14A Khayaban-e-Iqbal',       'Clifton Block 5',  'Karachi',   1, TRUE),   -- addr 1
(1,  'Work',   '3rd Floor, Ocean Tower',      'Clifton Block 9',  'Karachi',   1, FALSE),  -- addr 2
(2,  'Home',   '77 Gulshan Block 13D',        'Gulshan-e-Iqbal',  'Karachi',   2, TRUE),   -- addr 3
(2,  'Gym',    '2 Arena Tower, Dolmen Mall',  'Clifton',          'Karachi',   1, FALSE),  -- addr 4
(3,  'Home',   '22 Saddar Road',              'Saddar',           'Karachi',   3, TRUE),   -- addr 5
(4,  'Home',   '9 DHA Phase 5',               'DHA Karachi',      'Karachi',   4, TRUE),   -- addr 6
(5,  'Home',   '45 Gulberg III',              'Gulberg',          'Lahore',    8, TRUE),   -- addr 7
(5,  'Office', 'Plot 12, MM Alam Road',       'MM Alam',          'Lahore',   10, FALSE),  -- addr 8
(6,  'Home',   '101 F-7/2',                   'F-7',              'Islamabad',13, TRUE),   -- addr 9
(7,  'Home',   '88 Gulshan Block 6',          'Gulshan-e-Iqbal',  'Karachi',   2, TRUE),   -- addr 10
(7,  'Parents','5 Clifton Block 2',           'Clifton',          'Karachi',   1, FALSE),  -- addr 11
(8,  'Home',   '33 F-10/3',                   'F-10',             'Islamabad',14, TRUE),   -- addr 12
(9,  'Home',   '60 DHA Phase 1',              'DHA Karachi',      'Karachi',   4, TRUE),   -- addr 13
(10, 'Home',   '21 Johar Town Block A',       'Johar Town',       'Lahore',   11, TRUE),   -- addr 14
(11, 'Home',   '7 E-11/2 Markaz',             'E-11',             'Islamabad',15, TRUE),   -- addr 15
(12, 'Home',   '14 North Nazimabad Block B',  'North Nazimabad',  'Karachi',   5, TRUE),   -- addr 16
(13, 'Home',   '99 Boat Basin Block 6',       'Boat Basin',       'Karachi',   6, TRUE),   -- addr 17
(13, 'Office', '1st Floor, Dolmen City Mall', 'Clifton',          'Karachi',   1, FALSE),  -- addr 18
(14, 'Home',   '33 Bahria Phase 4',           'Bahria',           'Rawalpindi',17,TRUE),   -- addr 19
(15, 'Home',   '12 Liberty Market',           'Gulberg',          'Lahore',    8, TRUE),   -- addr 20
(16, 'Home',   '45 Block 5 Gulshan',          'Gulshan-e-Iqbal',  'Karachi',   2, TRUE),   -- addr 21
(17, 'Home',   '8 Johar Town Phase 2',        'Johar Town',       'Lahore',   11, TRUE),   -- addr 22
(18, 'Home',   '22 F-10/2',                   'F-10',             'Islamabad',14, TRUE),   -- addr 23
(19, 'Home',   '3 Boat Basin Lane 4',         'Boat Basin',       'Karachi',   6, TRUE),   -- addr 24
(20, 'Home',   '9 Sadiqabad Main Blvd',       'Sadiqabad',        'Rawalpindi',18, TRUE);   -- addr 25

--  13. CATEGORY
INSERT INTO Category (name, description, sort_order) VALUES
('Burgers',      'Smash, crispy, and gourmet burgers',              1),
('Pizzas',       'Classic, gourmet, and stuffed-crust pizzas',      2),
('Sides',        'Fries, rings, nuggets, and sharing platters',     3),
('Beverages',    'Shakes, juices, sodas, and specialty drinks',     4),
('Desi Mains',   'Karahi, biryani, nihari, and traditional mains',  5),
('Desi Breads',  'Naan, roti, and paratha',                        6),
('Desi Starters','Kebabs, tikka, and chaat',                       7),
('Sushi & Rolls','Nigiri, maki, uramaki, and specialty rolls',     8),
('Noodles',      'Chow mein, lo mein, and ramen',                  9),
('Wraps & Tacos','Burritos, tacos, quesadillas, and bowls',       10),
('Grills',       'Steaks, chops, BBQ platters, and grilled mains', 11),
('Seafood',      'Prawns, fish, crab, and seafood platters',       12),
('Desserts',     'Cakes, pastries, waffles, and ice cream',        13),
('Breakfast',    'Morning items — eggs, sandwiches, and drinks',   14),
('Soups',        'Broths, cream soups, and noodle soups',          15);

--  14. MENU
INSERT INTO Menu (branch_id, name, description, start_date, end_date, status) VALUES
(1,  'BH Clifton All-Day Menu',    'Full burger and sides menu',              '2026-01-01','2027-12-31','active'),
(1,  'BH Clifton Breakfast',       'Morning breakfast specials',              '2026-01-01','2027-12-31','active'),
(2,  'BH Gulshan All-Day Menu',    'Full burger and sides menu',              '2026-01-01','2027-12-31','active'),
(3,  'BH DHA All-Day Menu',        'Full menu with DHA exclusives',           '2026-01-01','2027-12-31','active'),
(4,  'PP Saddar Full Menu',        'All pizzas, pastas, and sides',           '2026-01-01','2027-12-31','active'),
(5,  'PP North Nazimabad Menu',    'Pizzas and sides',                        '2026-01-01','2027-12-31','active'),
(6,  'Dessert Lab Full Menu',      'All desserts, shakes, and pastries',      '2026-01-01','2027-12-31','active'),
(7,  'DF Gulberg Lunch & Dinner',  'Full desi menu — mains, breads, kebabs',  '2026-01-01','2027-12-31','active'),
(7,  'DF Gulberg Weekend Sehri',   'Special sehri menu (Fri-Sun)',            '2026-03-01','2026-04-30','inactive'),
(8,  'DF DHA Lahore Menu',         'Desi mains for DHA branch',               '2026-01-01','2027-12-31','active'),
(9,  'DF Johar Town Menu',         'Full desi menu',                          '2026-01-01','2027-12-31','active'),
(10, 'Sushi Spot Full Menu',       'All rolls, nigiri, and sushi platters',   '2026-01-01','2027-12-31','active'),
(11, 'Noodle Republic Menu',       'Noodles, soups, and Chinese mains',       '2026-01-01','2027-12-31','active'),
(12, 'W&R F-7 Full Menu',          'Wraps, tacos, bowls, and drinks',         '2026-01-01','2027-12-31','active'),
(13, 'W&R F-10 Full Menu',         'Wraps, tacos, bowls, and drinks',         '2026-01-01','2027-12-31','active'),
(14, 'Grill Station Full Menu',    'Steaks, chops, grills, and seafood',      '2026-01-01','2027-12-31','active'),
(15, 'Seafood Harbour Full Menu',  'Fresh seafood, platters, and mains',      '2026-01-01','2027-12-31','active'),
(16, 'BH Boat Basin All-Day Menu', 'Full burger menu',                        '2026-01-01','2027-12-31','active'),
(17, 'DF Bahria Full Menu',        'Full desi menu — Rawalpindi',             '2026-01-01','2027-12-31','active'),
(18, 'PP Sadiqabad Full Menu',     'Pizzas, pasta, and sides',                '2026-01-01','2027-12-31','active');

--  15. MENU_SLOT
INSERT INTO Menu_Slot (menu_id, day_of_week, avail_from, avail_to) VALUES
(12,'Sat','12:00:00','15:00:00'),
(12,'Sun','12:00:00','16:00:00'),
(9, 'Fri','02:00:00','04:30:00'),
(9, 'Sat','02:00:00','04:30:00'),
(9, 'Sun','02:00:00','04:30:00');

--  16. MENU_ITEM
-- Items numbered sequentially; menu 9 has NO items so numbering skips straight through.
INSERT INTO Menu_Item (menu_id, category_id, name, description, price, prep_time_min, is_available, status) VALUES
-- ── Menu 1: BH Clifton All-Day (items 1–10) ──────────────────
(1, 1,  'Classic Smash Burger',      'Double smash patty, American cheese, pickles, smash sauce',    550.00,12,TRUE,'active'), -- 1
(1, 1,  'Spicy Chicken Burger',      'Crispy fried chicken, sriracha mayo, coleslaw, brioche bun',   500.00,10,TRUE,'active'), -- 2
(1, 1,  'Mushroom Swiss Burger',     'Beef patty, sautéed mushrooms, Swiss cheese, garlic aioli',    620.00,14,TRUE,'active'), -- 3
(1, 1,  'Double Stack Smash',        'Triple beef smash, double cheese, caramelised onion',          750.00,15,TRUE,'active'), -- 4
(1, 1,  'Crispy Fish Burger',        'Beer-battered fish fillet, tartar sauce, lettuce',             520.00,12,TRUE,'active'), -- 5
(1, 3,  'Loaded Cheese Fries',       'Crispy fries, cheese sauce, jalapeños, spring onion',          300.00, 8,TRUE,'active'), -- 6
(1, 3,  'Onion Rings (8 pcs)',       'Beer-battered crispy onion rings with ranch dip',              250.00, 7,TRUE,'active'), -- 7
(1, 4,  'Chocolate Lava Shake',      'Belgian chocolate milkshake with lava sauce',                  380.00, 5,TRUE,'active'), -- 8
(1, 4,  'Salted Caramel Shake',      'Thick caramel shake with sea salt whip',                       360.00, 5,TRUE,'active'), -- 9
(1, 4,  'Oreo Crunch Shake',         'Blended Oreo shake with cookie crumble topping',               350.00, 5,TRUE,'active'), -- 10
-- ── Menu 2: BH Clifton Breakfast (items 11–15) ───────────────
(2,14,  'Breakfast Egg Burger',      'Fried egg, beef patty, cheddar, sriracha on toasted bun',      450.00,10,TRUE,'active'), -- 11
(2,14,  'Chicken & Egg Wrap',        'Scrambled egg, grilled chicken, cheese in a tortilla',         400.00, 8,TRUE,'active'), -- 12
(2,14,  'Classic Pancakes (3 pcs)',  'Fluffy buttermilk pancakes with maple syrup and butter',       350.00,12,TRUE,'active'), -- 13
(2, 4,  'Fresh Orange Juice',        'Freshly squeezed orange juice',                                200.00, 3,TRUE,'active'), -- 14
(2, 4,  'Iced Americano',            'Double espresso over ice with cold water',                      220.00, 4,TRUE,'active'), -- 15
-- ── Menu 3: BH Gulshan All-Day (items 16–21) ─────────────────
(3, 1,  'BBQ Bacon Burger',          'Beef patty, smoked bacon, BBQ sauce, cheddar, pickles',        620.00,12,TRUE,'active'), -- 16
(3, 1,  'Smoky BBQ Double',          'Double patty, double bacon, BBQ mayo, crispy onion',           780.00,15,TRUE,'active'), -- 17
(3, 1,  'Zinger Classic',            'Crispy chicken fillet, coleslaw, mayo, sesame bun',            490.00,10,TRUE,'active'), -- 18
(3, 3,  'Crispy Onion Rings',        'Beer-battered onion rings with chipotle dip',                  250.00, 7,TRUE,'active'), -- 19
(3, 4,  'Strawberry Shake',          'Fresh strawberry blended milkshake',                           320.00, 5,TRUE,'active'), -- 20
(3, 4,  'Mango Shake',               'Fresh mango blended with full-fat milk',                       330.00, 5,TRUE,'active'), -- 21
-- ── Menu 4: BH DHA Karachi (items 22–26) ─────────────────────
(4, 1,  'Truffle Smash Burger',      'Wagyu smash, truffle aioli, caramelised onion, brioche',       850.00,15,TRUE,'active'), -- 22
(4, 1,  'Black Bean Veggie Burger',  'Spiced black bean patty, avocado, lettuce, chipotle',          550.00,12,TRUE,'active'), -- 23
(4, 3,  'Truffle Fries',             'Shoestring fries, truffle oil, parmesan, herb salt',           380.00,10,TRUE,'active'), -- 24
(4, 3,  'Chicken Tenders (5 pcs)',   'Crispy chicken strips with honey mustard and buffalo sauce',   420.00,12,TRUE,'active'), -- 25
(4, 4,  'Nutella Banana Shake',      'Blended Nutella and banana milkshake',                         400.00, 5,TRUE,'active'), -- 26
-- ── Menu 5: Pizza Planet Saddar (items 27–36) ────────────────
(5, 2,  'Margherita Pizza',          'Tomato base, buffalo mozzarella, fresh basil',                 700.00,20,TRUE,'active'), -- 27
(5, 2,  'Pepperoni Feast',           'Double pepperoni, mozzarella, tomato, oregano',                850.00,22,TRUE,'active'), -- 28
(5, 2,  'BBQ Chicken Pizza',         'Grilled chicken, BBQ sauce, red onion, mozzarella',            900.00,22,TRUE,'active'), -- 29
(5, 2,  'Prawn Diavola',             'Tiger prawns, chilli flakes, garlic, tomato, mozzarella',     1050.00,25,TRUE,'active'), -- 30
(5, 2,  'Veggie Supreme',            'Bell peppers, olives, mushrooms, corn, mozzarella',            780.00,20,TRUE,'active'), -- 31
(5, 2,  'Meat Lovers Feast',         'Beef, chicken, pepperoni, bacon, mozzarella',                 1100.00,25,TRUE,'active'), -- 32
(5, 3,  'Garlic Bread (6 pcs)',      'Toasted baguette, herb garlic butter, cheese dip',             200.00, 8,TRUE,'active'), -- 33
(5, 3,  'Pasta Arrabiata',           'Penne in spicy tomato sauce with fresh herbs',                 500.00,18,TRUE,'active'), -- 34
(5, 4,  'Pepsi 1.5L',               'Chilled Pepsi bottle',                                         150.00, 1,TRUE,'active'), -- 35
(5, 4,  'Fanta 1.5L',               'Chilled Fanta bottle',                                         150.00, 1,TRUE,'active'), -- 36
-- ── Menu 6: Pizza Planet North Nazimabad (items 37–41) ───────
(6, 2,  'Margherita Pizza',          'Classic tomato and mozzarella',                                700.00,20,TRUE,'active'), -- 37
(6, 2,  'BBQ Chicken Pizza',         'Grilled chicken, BBQ, onion',                                  900.00,22,TRUE,'active'), -- 38
(6, 2,  'Double Decker Stuffed Crust','Stuffed crust pizza with two-layer toppings',                1200.00,30,TRUE,'active'), -- 39
(6, 3,  'Garlic Bread (6 pcs)',      'Herbed garlic toast with cheese dip',                          200.00, 8,TRUE,'active'), -- 40
(6, 4,  'Pepsi 1.5L',               'Chilled Pepsi bottle',                                         150.00, 1,TRUE,'active'), -- 41
-- ── Menu 7: Dessert Lab Clifton (items 42–49) ────────────────
(7,13,  'Molten Lava Cake',          'Warm chocolate cake with liquid centre, vanilla ice cream',    450.00,15,TRUE,'active'), -- 42
(7,13,  'Lotus Biscoff Cheesecake',  'No-bake cheesecake with Biscoff crumble and caramel drizzle', 550.00, 5,TRUE,'active'), -- 43
(7,13,  'Nutella Waffle Stack',      'Belgian waffles, Nutella, banana, whipped cream',              500.00,12,TRUE,'active'), -- 44
(7,13,  'Mango Sorbet (2 scoops)',   'House-made fresh mango sorbet',                                300.00, 2,TRUE,'active'), -- 45
(7,13,  'Red Velvet Cake Slice',     'Moist red velvet with cream cheese frosting',                  400.00, 2,TRUE,'active'), -- 46
(7,13,  'Churros (6 pcs)',           'Fried churros dusted with cinnamon sugar, chocolate dip',      350.00,10,TRUE,'active'), -- 47
(7, 4,  'Lotus Shake',               'Crushed Lotus, vanilla ice cream, caramel sauce',              480.00, 5,TRUE,'active'), -- 48
(7, 4,  'Matcha Latte (Iced)',       'Japanese matcha, oat milk, honey, over ice',                   350.00, 4,TRUE,'active'), -- 49
-- ── Menu 8: Desi Flames Gulberg (items 50–63) ────────────────
(8, 5,  'Chicken Karahi',            'Tomato-based karahi, boneless chicken, fresh ginger',         1100.00,25,TRUE,'active'), -- 50
(8, 5,  'Mutton Karahi',             'Slow-cooked mutton in spiced tomato gravy',                   1500.00,35,TRUE,'active'), -- 51
(8, 5,  'Mutton Biryani',            'Dum biryani, slow-cooked mutton, raita, salad',                950.00,30,TRUE,'active'), -- 52
(8, 5,  'Chicken Biryani',           'Fragrant basmati, whole masala chicken pieces, raita',         750.00,25,TRUE,'active'), -- 53
(8, 5,  'Beef Nihari',               'Slow-cooked beef shank in rich nihari gravy, naan',           1200.00,40,TRUE,'active'), -- 54
(8, 5,  'Daal Makhni',               'Black lentils, cream, butter, cooked overnight',               600.00,20,TRUE,'active'), -- 55
(8, 7,  'Seekh Kebab Platter (6 pcs)','Spiced minced beef seekh kebabs, naan, mint chutney',        750.00,20,TRUE,'active'), -- 56
(8, 7,  'Chicken Tikka (6 pcs)',     'Tandoor-grilled chicken tikka, salad, chutney',                800.00,25,TRUE,'active'), -- 57
(8, 7,  'Reshmi Kebab (4 pcs)',      'Creamy chicken mince kebab, paratha, raita',                   650.00,20,TRUE,'active'), -- 58
(8, 6,  'Tandoori Naan',             'Freshly baked tandoori naan',                                  100.00, 5,TRUE,'active'), -- 59
(8, 6,  'Garlic Naan',               'Tandoori naan with garlic and butter',                         130.00, 5,TRUE,'active'), -- 60
(8, 6,  'Butter Paratha',            'Layered paratha with salted butter',                            80.00, 5,TRUE,'active'), -- 61
(8, 4,  'Kashmiri Tea',              'Pink sheer chai with cardamom, cream, and pistachios',         200.00, 5,TRUE,'active'), -- 62
(8, 4,  'Sweet Lassi',               'Chilled yogurt drink with sugar and rose water',               200.00, 3,TRUE,'active'), -- 63
-- ── Menu 10: DF DHA Lahore (items 64–69) ─────────────────────
(10,5,  'Chicken Karahi',            'Tomato-based karahi with boneless chicken',                   1100.00,25,TRUE,'active'), -- 64
(10,5,  'Mutton Biryani',            'Dum biryani with bone-in mutton',                              950.00,30,TRUE,'active'), -- 65
(10,5,  'Paya Soup',                 'Traditional trotters soup, ginger, coriander',                 700.00,45,TRUE,'active'), -- 66
(10,7,  'Seekh Kebab Platter (6 pcs)','Minced beef seekh on naan with chutney',                     750.00,20,TRUE,'active'), -- 67
(10,6,  'Tandoori Naan',             'Freshly baked tandoori naan',                                  100.00, 5,TRUE,'active'), -- 68
(10,4,  'Sweet Lassi',               'Chilled yogurt drink',                                         200.00, 3,TRUE,'active'), -- 69
-- ── Menu 11: DF Johar Town (items 70–74) ─────────────────────
(11,5,  'Chicken Karahi',            'Juicy boneless karahi',                                       1100.00,25,TRUE,'active'), -- 70
(11,5,  'Chicken Biryani',           'Fragrant dum biryani with chicken',                            750.00,25,TRUE,'active'), -- 71
(11,7,  'Mixed Boti Platter',        'Chicken boti, beef boti, seekh, naan, chutney',               1200.00,30,TRUE,'active'), -- 72
(11,6,  'Tandoori Naan',             'Tandoor-baked naan bread',                                     100.00, 5,TRUE,'active'), -- 73
(11,4,  'Kashmiri Tea',              'Pink chai with cardamom and cream',                             200.00, 5,TRUE,'active'), -- 74
-- ── Menu 12: Sushi Spot MM Alam (items 75–83) ────────────────
(12,8,  'Salmon Nigiri (2 pcs)',     'Fresh Atlantic salmon over seasoned sushi rice',               600.00,15,TRUE,'active'), -- 75
(12,8,  'Tuna Sashimi (5 pcs)',      'Premium yellowfin tuna, soy, wasabi, pickled ginger',         800.00,10,TRUE,'active'), -- 76
(12,8,  'Dragon Roll (8 pcs)',       'Shrimp tempura, avocado top, eel sauce, sesame',              950.00,18,TRUE,'active'), -- 77
(12,8,  'California Roll (8 pcs)',   'Imitation crab, cucumber, avocado, sesame',                   750.00,15,TRUE,'active'), -- 78
(12,8,  'Volcano Roll (8 pcs)',      'Spicy tuna, cucumber, sriracha mayo, tobiko',                 900.00,18,TRUE,'active'), -- 79
(12,8,  'Prawn Tempura Roll (8 pcs)','Crispy tempura prawn, avocado, spicy mayo',                  850.00,20,TRUE,'active'), -- 80
(12,8,  'Rainbow Roll (8 pcs)',      'California base topped with 5 types of sashimi',             1200.00,22,TRUE,'active'), -- 81
(12,15, 'Miso Soup',                 'Traditional dashi miso with tofu and seaweed',                200.00, 5,TRUE,'active'), -- 82
(12,4,  'Matcha Lemonade',           'Green tea, lemon, honey, sparkling water',                    280.00, 4,TRUE,'active'), -- 83
-- ── Menu 13: Noodle Republic Gulberg (items 84–90) ───────────
(13,9,  'Chicken Chow Mein',         'Stir-fried noodles, chicken strips, vegetables, soy sauce',  650.00,15,TRUE,'active'), -- 84
(13,9,  'Beef Lo Mein',              'Soft noodles, tender beef slices, oyster sauce, bok choy',   750.00,18,TRUE,'active'), -- 85
(13,9,  'Shrimp Hakka Noodles',      'Spiced hakka noodles with garlic shrimp and peppers',        800.00,18,TRUE,'active'), -- 86
(13,9,  'Pad Thai (Chicken)',        'Rice noodles, peanuts, egg, tamarind, spring onion',         700.00,15,TRUE,'active'), -- 87
(13,15, 'Hot & Sour Soup',           'Classic Chinese hot and sour soup with tofu and egg',         350.00,10,TRUE,'active'), -- 88
(13,15, 'Wonton Soup',               'Pork and shrimp wontons in a clear chicken broth',            400.00,12,TRUE,'active'), -- 89
(13,4,  'Jasmine Tea (Pot)',         'Fragrant hot jasmine tea, serves 2',                          220.00, 4,TRUE,'active'), -- 90
-- ── Menu 14: Wrap & Roll F-7 (items 91–98) ───────────────────
(14,10, 'Chicken Burrito',           'Grilled chicken, rice, beans, pico de gallo, sour cream',    650.00,12,TRUE,'active'), -- 91
(14,10, 'Beef Burrito',              'Spiced beef mince, rice, beans, guacamole, cheese',          700.00,12,TRUE,'active'), -- 92
(14,10, 'Veggie Wrap',               'Grilled peppers, hummus, feta, cucumber in wheat wrap',       500.00,10,TRUE,'active'), -- 93
(14,10, 'Fish Tacos (3 pcs)',        'Beer-battered fish, slaw, chipotle crema, lime',             620.00,14,TRUE,'active'), -- 94
(14,10, 'Shrimp Quesadilla',         'Garlic shrimp, cheddar, salsa verde, grilled tortilla',      680.00,12,TRUE,'active'), -- 95
(14,10, 'Burrito Bowl',              'Deconstructed burrito over cilantro-lime rice',               600.00,10,TRUE,'active'), -- 96
(14,4,  'Horchata',                  'Sweet Mexican rice milk with cinnamon',                       250.00, 3,TRUE,'active'), -- 97
(14,4,  'Agua Fresca (Watermelon)',  'Fresh watermelon water with lime and mint',                   220.00, 3,TRUE,'active'), -- 98
-- ── Menu 15: Wrap & Roll F-10 (items 99–103) ─────────────────
(15,10, 'Chicken Burrito',           'Grilled chicken, rice, beans, salsa, sour cream',            650.00,12,TRUE,'active'), -- 99
(15,10, 'Beef Taco (3 pcs)',         'Crispy corn shell, spiced beef, lettuce, pico, cheese',      580.00,12,TRUE,'active'), -- 100
(15,10, 'Veggie Bowl',               'Roasted veggies, beans, guacamole, over quinoa',             520.00,10,TRUE,'active'), -- 101
(15,4,  'Horchata',                  'Mexican rice milk, cinnamon, vanilla',                        250.00, 3,TRUE,'active'), -- 102
(15,4,  'Iced Hibiscus Tea',         'Flor de jamaica with honey and lime over ice',                220.00, 3,TRUE,'active'), -- 103
-- ── Menu 16: Grill Station E-11 (items 104–110) ──────────────
(16,11, '250g Sirloin Steak',        'Grass-fed sirloin, garlic butter, grilled veggies, fries',  1800.00,25,TRUE,'active'), -- 104
(16,11, 'Lamb Chops (3 pcs)',        'Herb-marinated lamb chops, mint sauce, mashed potato',      1600.00,25,TRUE,'active'), -- 105
(16,11, 'Mixed BBQ Grill Platter',   'Beef seekh, lamb chops, chicken tikka, naan, chutney',      2200.00,35,TRUE,'active'), -- 106
(16,11, 'Chicken Peri Peri',         'Whole grilled chicken, peri peri marinade, garlic bread',   1400.00,30,TRUE,'active'), -- 107
(16,12, 'Grilled Tiger Prawns (8 pcs)','Garlic-butter tiger prawns, lemon, garlic rice',          1600.00,20,TRUE,'active'), -- 108
(16,3,  'Grilled Corn on the Cob',   'Sweet corn, herb butter, chilli flakes',                     220.00, 8,TRUE,'active'), -- 109
(16,4,  'Grapefruitade',             'Fresh grapefruit, honey, sparkling water',                   280.00, 3,TRUE,'active'), -- 110
-- ── Menu 17: Seafood Harbour Boat Basin (items 111–118) ──────
(17,12, 'Grilled Hammour',           'Whole hammour fish, garlic lemon butter, served with rice', 2500.00,30,TRUE,'active'), -- 111
(17,12, 'Prawn Masala',              'Tiger prawns in spiced tomato masala, naan',                1800.00,25,TRUE,'active'), -- 112
(17,12, 'Lobster Thermidor',         'Half lobster, cream sauce, gratin, garlic bread',           4500.00,40,TRUE,'active'), -- 113
(17,12, 'Calamari Rings (12 pcs)',   'Crispy fried calamari, marinara, chipotle dip',              900.00,15,TRUE,'active'), -- 114
(17,12, 'Crab Cake (2 pcs)',         'Blue crab cake, remoulade sauce, lemon',                    1200.00,18,TRUE,'active'), -- 115
(17,12, 'Fish & Chips',              'Battered hammour, thick-cut chips, tartar, mushy peas',     1100.00,20,TRUE,'active'), -- 116
(17,15, 'Tom Yum Seafood Soup',      'Thai prawn and squid tom yum broth',                         650.00,15,TRUE,'active'), -- 117
(17,4,  'Virgin Mojito',             'Fresh lime, mint, sugar, soda',                              280.00, 3,TRUE,'active'), -- 118
-- ── Menu 18: BH Boat Basin (items 119–123) ───────────────────
(18,1,  'Classic Smash Burger',      'Double smash, American cheese, smash sauce, pickles',        550.00,12,TRUE,'active'), -- 119
(18,1,  'Surf & Turf Burger',        'Beef patty, grilled prawn, garlic aioli, lettuce',           850.00,18,TRUE,'active'), -- 120
(18,1,  'Spicy Chicken Burger',      'Crispy chicken, sriracha, coleslaw, brioche bun',            500.00,10,TRUE,'active'), -- 121
(18,3,  'Loaded Cheese Fries',       'Cheese sauce, jalapeño, crispy onion',                       300.00, 8,TRUE,'active'), -- 122
(18,4,  'Chocolate Lava Shake',      'Belgian chocolate milkshake, hot lava sauce',                380.00, 5,TRUE,'active'), -- 123
-- ── Menu 19: DF Bahria (items 124–129) ───────────────────────
(19,5,  'Chicken Karahi',            'Classic tomato karahi, boneless chicken',                   1100.00,25,TRUE,'active'), -- 124
(19,5,  'Mutton Biryani',            'Dum biryani with bone-in mutton and raita',                  950.00,30,TRUE,'active'), -- 125
(19,7,  'Seekh Kebab Platter (6 pcs)','Minced beef seekh kebabs, mint chutney, naan',             750.00,20,TRUE,'active'), -- 126
(19,5,  'Beef Nihari',               'Rich slow-cooked nihari, marrow, naan',                     1200.00,40,TRUE,'active'), -- 127
(19,6,  'Tandoori Naan',             'Freshly baked naan',                                         100.00, 5,TRUE,'active'), -- 128
(19,4,  'Kashmiri Tea',              'Pink chai with cream and pistachios',                         200.00, 5,TRUE,'active'), -- 129
-- ── Menu 20: PP Sadiqabad (items 130–134) ────────────────────
(20,2,  'Margherita Pizza',          'Classic tomato base, mozzarella, basil',                     700.00,20,TRUE,'active'), -- 130
(20,2,  'Pepperoni Feast',           'Double pepperoni, mozzarella, tomato sauce',                 850.00,22,TRUE,'active'), -- 131
(20,2,  'BBQ Chicken Pizza',         'Grilled chicken, BBQ sauce, red onion',                      900.00,22,TRUE,'active'), -- 132
(20,3,  'Garlic Bread (6 pcs)',      'Herb garlic toast with cheese dip',                          200.00, 8,TRUE,'active'), -- 133
(20,4,  'Pepsi 1.5L',               'Chilled Pepsi',                                              150.00, 1,TRUE,'active'); -- 134

--  17. ITEM_CUSTOMIZATION_OPTION
INSERT INTO Item_Customization_Option (item_id, name, extra_price, is_available) VALUES
-- Classic Smash Burger (item 1)
(1,  'Extra Patty',           150.00, TRUE),
(1,  'Extra Cheese Slice',     50.00, TRUE),
(1,  'No Pickles',              0.00, TRUE),
(1,  'Add Bacon',             100.00, TRUE),
-- Spicy Chicken Burger (item 2)
(2,  'Extra Spicy',             0.00, TRUE),
(2,  'Add Cheese',             50.00, TRUE),
(2,  'No Coleslaw',             0.00, TRUE),
-- Mushroom Swiss Burger (item 3)
(3,  'Extra Mushrooms',        60.00, TRUE),
(3,  'Add Bacon',             100.00, TRUE),
-- Double Stack Smash (item 4)
(4,  'Extra Patty',           150.00, TRUE),
(4,  'No Onion',                0.00, TRUE),
-- Loaded Cheese Fries (item 6)
(6,  'Extra Cheese Sauce',     50.00, TRUE),
(6,  'Add Chicken Topping',    80.00, TRUE),
-- BBQ Bacon Burger (item 16)
(16, 'Extra Bacon',           100.00, TRUE),
(16, 'Add Avocado',            80.00, TRUE),
-- Margherita Pizza PP Saddar (item 27)
(27, 'Thin Crust',              0.00, TRUE),
(27, 'Stuffed Crust',         100.00, TRUE),
(27, 'Add Extra Cheese',       80.00, TRUE),
-- Pepperoni Feast PP Saddar (item 28)
(28, 'Large Size',            150.00, TRUE),
(28, 'Extra Pepperoni',       100.00, TRUE),
-- BBQ Chicken Pizza PP Saddar (item 29)
(29, 'Add Extra Chicken',     120.00, TRUE),
(29, 'Make Spicy',              0.00, TRUE),
-- Prawn Diavola (item 30)
(30, 'Add Extra Prawns',      200.00, TRUE),
-- Chicken Karahi DF Gulberg (item 50)
(50, 'Extra Naan',             80.00, TRUE),
(50, 'Less Spicy',              0.00, TRUE),
(50, 'Extra Gravy',            60.00, TRUE),
-- Mutton Biryani DF Gulberg (item 52)
(52, 'Extra Raita',            60.00, TRUE),
(52, 'Extra Portion',         200.00, TRUE),
-- Dragon Roll Sushi Spot (item 77)
(77, 'Extra Eel Sauce',        30.00, TRUE),
(77, 'Add Spicy Mayo',         20.00, TRUE),
-- Chicken Burrito Wrap & Roll F-7 (item 91)
(91, 'Add Guacamole',          80.00, TRUE),
(91, 'Make it Large',         100.00, TRUE),
(91, 'No Beans',                0.00, TRUE),
-- 250g Sirloin Steak Grill Station (item 104)
(104,'Upgrade to 400g',       800.00, TRUE),
(104,'Extra Garlic Butter',    60.00, TRUE),
(104,'Add Peppercorn Sauce',   80.00, TRUE),
-- Classic Smash Burger BH Boat Basin (item 119)
(119,'Extra Patty',           150.00, TRUE),
(119,'Add Bacon',             100.00, TRUE);

--  18. INGREDIENT
INSERT INTO Ingredient (name, unit, description) VALUES
('Beef Patty',             'pcs','Fresh 180g ground beef smash patty'),         -- 1
('Chicken Breast',         'kg', 'Boneless skinless chicken breast'),            -- 2
('Burger Bun',             'pcs','Brioche sesame seed bun'),                     -- 3
('Cheddar Cheese',         'pcs','American cheddar slice'),                      -- 4
('Lettuce',                'kg', 'Iceberg lettuce'),                             -- 5
('Tomato',                 'kg', 'Fresh ripe tomatoes'),                         -- 6
('Pickles',                'kg', 'Sliced dill pickles'),                         -- 7
('Potato (Fries)',         'kg', 'Russet potatoes for frying'),                  -- 8
('Pizza Dough Ball',       'pcs','280g hand-stretched dough'),                   -- 9
('Pizza Sauce',            'L',  'San Marzano tomato-basil sauce'),              -- 10
('Mozzarella Cheese',      'kg', 'Low-moisture mozzarella block'),               -- 11
('Pepperoni',              'kg', 'Sliced beef pepperoni'),                       -- 12
('Whole Chicken (Karahi)', 'kg', 'Skinless whole chicken, cut for karahi'),      -- 13
('Basmati Rice',           'kg', 'Long grain aged basmati'),                     -- 14
('Mutton Bone-In',         'kg', 'Bone-in mutton shoulder pieces'),              -- 15
('Seekh Kebab Mix',        'kg', 'Spiced minced beef for seekh kebabs'),         -- 16
('Atlantic Salmon',        'kg', 'Fresh skinless salmon fillet'),                -- 17
('Sushi Rice',             'kg', 'Short grain Japanese sushi rice'),             -- 18
('Nori Sheet',             'pcs','Full-size dried seaweed sheet'),               -- 19
('Avocado',                'pcs','Ripe Hass avocado'),                           -- 20
('Flour Tortilla',         'pcs','10-inch wheat flour tortilla'),                -- 21
('Black Beans',            'kg', 'Cooked black beans'),                          -- 22
('Salsa',                  'kg', 'Fresh pico de gallo salsa'),                   -- 23
('Cocoa Powder',           'kg', 'Dutch-process premium cocoa'),                 -- 24
('Full-Fat Milk',          'L',  'Full-fat fresh pasteurised milk'),             -- 25
('Garlic',                 'kg', 'Fresh garlic cloves'),                         -- 26
('Onion',                  'kg', 'Brown onions'),                                -- 27
('Sunflower Oil',          'L',  'Refined sunflower cooking oil'),               -- 28
('Bacon',                  'pcs','Smoked streaky bacon rasher'),                 -- 29
('Mushroom',               'kg', 'Fresh button mushrooms'),                      -- 30
('Swiss Cheese',           'pcs','Swiss cheese slice'),                          -- 31
('Egg',                    'pcs','Large free-range egg'),                        -- 32
('Butter',                 'kg', 'Unsalted butter'),                             -- 33
('Wheat Flour',            'kg', 'All-purpose wheat flour'),                     -- 34
('Sirloin Steak',          'kg', 'Grass-fed sirloin steak'),                     -- 35
('Lamb Chops',             'pcs','Frenched lamb rib chop'),                      -- 36
('Tiger Prawns',           'kg', 'Fresh shell-on tiger prawns'),                 -- 37
('Hammour Fish',           'kg', 'Fresh whole hammour (grouper)'),               -- 38
('Calamari',               'kg', 'Fresh cleaned squid rings'),                   -- 39
('Yellowfin Tuna',         'kg', 'Sashimi-grade yellowfin tuna'),                -- 40
('Imitation Crab',         'kg', 'Surimi crab sticks'),                          -- 41
('Egg Noodles',            'kg', 'Dried wheat egg noodles'),                     -- 42
('Bok Choy',               'kg', 'Fresh baby bok choy'),                         -- 43
('Soy Sauce',              'L',  'Light soy sauce'),                             -- 44
('Oyster Sauce',           'L',  'Premium oyster sauce'),                        -- 45
('Coconut Milk',           'L',  'Full-fat coconut milk'),                       -- 46
('Lemongrass',             'kg', 'Fresh lemongrass stalks'),                     -- 47
('Ginger',                 'kg', 'Fresh ginger root'),                           -- 48
('Penne Pasta',            'kg', 'Dried penne rigate'),                          -- 49
('Heavy Cream',            'L',  'Full-fat double cream'),                       -- 50
('Guacamole',              'kg', 'House-made fresh guacamole'),                  -- 51
('Corn Tortilla',          'pcs','6-inch corn tortilla shell'),                  -- 52
('Yogurt',                 'kg', 'Full-fat plain yogurt'),                       -- 53
('Beef Shank',             'kg', 'Slow-cook beef shank for nihari'),             -- 54
('Black Lentil',           'kg', 'Whole black lentils (urad dal)'),              -- 55
('Chicken Tikka Mix',      'kg', 'Marinated chicken for tikka');                 -- 56

--  19. RECIPE  (all item_ids corrected to match actual auto-increment values)
INSERT INTO Recipe (item_id, ingredient_id, quantity_needed) VALUES
-- Classic Smash Burger (item 1)
(1,  1, 2.000),(1,  3, 1.000),(1,  4, 2.000),(1,  7, 0.030),(1, 28, 0.010),
-- Spicy Chicken Burger (item 2)
(2,  2, 0.200),(2,  3, 1.000),(2,  5, 0.050),(2, 26, 0.010),
-- Mushroom Swiss Burger (item 3)
(3,  1, 1.000),(3,  3, 1.000),(3, 30, 0.100),(3, 31, 1.000),(3, 26, 0.010),
-- Double Stack Smash (item 4)
(4,  1, 3.000),(4,  3, 1.000),(4,  4, 2.000),(4, 27, 0.050),
-- Loaded Cheese Fries (item 6)
(6,  8, 0.250),(6,  4, 1.000),(6, 28, 0.005),
-- Breakfast Egg Burger (item 11)
(11, 1, 1.000),(11, 3, 1.000),(11, 4, 1.000),(11,32, 1.000),
-- BBQ Bacon Burger (item 16)
(16, 1, 1.000),(16, 3, 1.000),(16, 4, 1.000),(16,29, 2.000),
-- Margherita Pizza PP Saddar (item 27)
(27, 9, 1.000),(27,10, 0.080),(27,11, 0.150),
-- Pepperoni Feast (item 28)
(28, 9, 1.000),(28,10, 0.080),(28,11, 0.200),(28,12, 0.100),
-- BBQ Chicken Pizza (item 29)
(29, 9, 1.000),(29,10, 0.060),(29, 2, 0.150),(29,11, 0.150),(29,27, 0.060),
-- Pasta Arrabiata (item 34)
(34,49, 0.150),(34,10, 0.100),(34,26, 0.020),(34, 6, 0.080),
-- Chicken Karahi DF Gulberg (item 50)
(50,13, 0.750),(50,26, 0.030),(50,27, 0.100),(50, 6, 0.200),(50,48, 0.020),
-- Mutton Biryani DF Gulberg (item 52)
(52,15, 0.500),(52,14, 0.300),(52,27, 0.100),(52,53, 0.150),
-- Beef Nihari DF Gulberg (item 54)
(54,54, 0.600),(54,26, 0.030),(54,48, 0.020),
-- Daal Makhni DF Gulberg (item 55)
(55,55, 0.200),(55,33, 0.050),(55,50, 0.100),
-- Seekh Kebab Platter DF Gulberg (item 56)
(56,16, 0.300),(56,27, 0.050),(56,26, 0.020),
-- Salmon Nigiri (item 75)
(75,17, 0.100),(75,18, 0.080),
-- Dragon Roll (item 77)
(77,37, 0.100),(77,18, 0.120),(77,19, 1.000),(77,20, 0.500),
-- California Roll (item 78)
(78,41, 0.120),(78,18, 0.120),(78,19, 1.000),(78,20, 0.500),
-- Chicken Chow Mein (item 84)
(84, 2, 0.200),(84,42, 0.150),(84,43, 0.100),(84,44, 0.030),(84,28, 0.010),
-- Chicken Burrito Wrap & Roll F-7 (item 91)
(91, 2, 0.200),(91,21, 1.000),(91,22, 0.100),(91,23, 0.060),(91,53, 0.060),
-- 250g Sirloin Steak (item 104)
(104,35, 0.250),(104,33, 0.030),(104,26, 0.020),(104, 8, 0.200),
-- Grilled Tiger Prawns (item 108)
(108,37, 0.300),(108,33, 0.040),(108,26, 0.020),(108,14, 0.100),
-- Grilled Hammour (item 111)
(111,38, 1.000),(111,33, 0.050),(111,26, 0.025),(111,14, 0.200),
-- Prawn Masala (item 112)
(112,37, 0.400),(112, 6, 0.150),(112,27, 0.080),(112,26, 0.030);

--  20. INVENTORY
INSERT INTO Inventory (branch_id, ingredient_id, quantity_on_hand, reorder_level, reorder_quantity, alert_triggered, qty_at_alert, alert_resolved, alerted_at) VALUES
(1,  1,  80.000,20.000,100.000,FALSE,NULL, FALSE,NULL),
(1,  2,  15.000, 5.000, 30.000,FALSE,NULL, FALSE,NULL),
(1,  3, 120.000,30.000,200.000,FALSE,NULL, FALSE,NULL),
(1,  4, 200.000,50.000,300.000,FALSE,NULL, FALSE,NULL),
(1,  7,  12.000, 5.000, 20.000,FALSE,NULL, FALSE,NULL),
(1,  8,  50.000,15.000, 60.000,FALSE,NULL, FALSE,NULL),
(1, 29,  80.000,20.000,100.000,FALSE,NULL, FALSE,NULL),
(1, 30,   8.000, 3.000, 15.000,FALSE,NULL, FALSE,NULL),
(2,  1,  60.000,20.000,100.000,FALSE,NULL, FALSE,NULL),
(2,  2,  10.000, 5.000, 30.000,TRUE, 10.000,FALSE,NOW()),
(2,  3,  90.000,30.000,200.000,FALSE,NULL, FALSE,NULL),
(2,  4, 150.000,50.000,300.000,FALSE,NULL, FALSE,NULL),
(2, 29,  60.000,20.000,100.000,FALSE,NULL, FALSE,NULL),
(3,  1,  70.000,20.000,100.000,FALSE,NULL, FALSE,NULL),
(3,  2,  18.000, 5.000, 30.000,FALSE,NULL, FALSE,NULL),
(3,  3, 100.000,30.000,200.000,FALSE,NULL, FALSE,NULL),
(3,  8,  40.000,15.000, 60.000,FALSE,NULL, FALSE,NULL),
(4,  9,  80.000,20.000,100.000,FALSE,NULL, FALSE,NULL),
(4, 10,  20.000, 5.000, 25.000,FALSE,NULL, FALSE,NULL),
(4, 11,  18.000, 5.000, 20.000,FALSE,NULL, FALSE,NULL),
(4, 12,   3.000, 2.000, 10.000,TRUE,  3.000,FALSE,NOW()),
(4, 49,   8.000, 2.000, 15.000,FALSE,NULL, FALSE,NULL),
(5,  9,  60.000,20.000,100.000,FALSE,NULL, FALSE,NULL),
(5, 10,  15.000, 5.000, 25.000,FALSE,NULL, FALSE,NULL),
(5, 11,  12.000, 5.000, 20.000,FALSE,NULL, FALSE,NULL),
(7, 13,  25.000, 5.000, 30.000,FALSE,NULL, FALSE,NULL),
(7, 14,  40.000,10.000, 50.000,FALSE,NULL, FALSE,NULL),
(7, 15,  20.000, 5.000, 25.000,FALSE,NULL, FALSE,NULL),
(7, 16,  15.000, 3.000, 20.000,FALSE,NULL, FALSE,NULL),
(7, 53,  10.000, 2.000, 15.000,FALSE,NULL, FALSE,NULL),
(7, 54,   8.000, 2.000, 12.000,TRUE,  8.000,FALSE,NOW()),
(7, 55,  12.000, 3.000, 15.000,FALSE,NULL, FALSE,NULL),
(10,17,   8.000, 2.000, 10.000,FALSE,NULL, FALSE,NULL),
(10,18,  15.000, 5.000, 20.000,FALSE,NULL, FALSE,NULL),
(10,19,  60.000,15.000, 80.000,FALSE,NULL, FALSE,NULL),
(10,20,  30.000, 8.000, 40.000,FALSE,NULL, FALSE,NULL),
(10,40,   5.000, 1.000,  8.000,TRUE,  5.000,FALSE,NOW()),
(12, 2,  12.000, 5.000, 30.000,FALSE,NULL, FALSE,NULL),
(12,21,  60.000,20.000, 80.000,FALSE,NULL, FALSE,NULL),
(12,22,   8.000, 2.000, 12.000,FALSE,NULL, FALSE,NULL),
(12,51,   5.000, 1.000,  8.000,FALSE,NULL, FALSE,NULL),
(15,38,  10.000, 2.000, 15.000,FALSE,NULL, FALSE,NULL),
(15,37,  12.000, 3.000, 15.000,FALSE,NULL, FALSE,NULL),
(15,39,   6.000, 2.000, 10.000,FALSE,NULL, FALSE,NULL),
(17,13,  20.000, 5.000, 30.000,FALSE,NULL, FALSE,NULL),
(17,14,  35.000,10.000, 50.000,FALSE,NULL, FALSE,NULL),
(17,15,  15.000, 5.000, 25.000,FALSE,NULL, FALSE,NULL),
(17,54,   6.000, 2.000, 10.000,FALSE,NULL, FALSE,NULL);

--  21. STOCK_TRANSACTION
INSERT INTO Stock_Transaction (inventory_id, txn_type, quantity, reference_id, note) VALUES
(1,  'IN',         100.000,NULL,'Opening stock — beef patties Clifton'),
(2,  'IN',          30.000,NULL,'Opening stock — chicken breast Clifton'),
(4,  'IN',         300.000,NULL,'Opening stock — cheddar cheese Clifton'),
(8,  'IN',          15.000,NULL,'Opening stock — mushrooms Clifton'),
(9,  'IN',         100.000,NULL,'Opening stock — beef patties Gulshan'),
(10, 'IN',          30.000,NULL,'Restock after low alert — chicken Gulshan'),
(10, 'OUT',         20.000,NULL,'Daily consumption — chicken Gulshan'),
(18, 'IN',         100.000,NULL,'Weekly pizza dough delivery Saddar'),
(19, 'IN',          25.000,NULL,'Weekly sauce delivery Saddar'),
(21, 'ADJUSTMENT',  -2.000,NULL,'Spoilage write-off — pepperoni Saddar'),
(21, 'IN',          10.000,NULL,'Emergency pepperoni restock'),
(26, 'IN',          30.000,NULL,'Opening stock — karahi chicken Gulberg'),
(27, 'IN',          50.000,NULL,'Opening stock — basmati rice Gulberg'),
(28, 'IN',          25.000,NULL,'Opening stock — mutton Gulberg'),
(31, 'ADJUSTMENT',  -1.500,NULL,'Shrinkage — beef shank Gulberg'),
(33, 'IN',          10.000,NULL,'Weekly salmon delivery Sushi Spot'),
(34, 'IN',          20.000,NULL,'Weekly sushi rice delivery'),
(37, 'IN',           8.000,NULL,'Opening stock — tuna Sushi Spot'),
(40, 'IN',          80.000,NULL,'Opening stock — tortillas Wrap & Roll F7'),
(44, 'IN',          15.000,NULL,'Opening stock — hammour Seafood Harbour'),
(46, 'IN',          20.000,NULL,'Opening stock — karahi chicken Bahria'),
(48, 'ADJUSTMENT', -0.500, NULL, 'Spoilage — beef shank Bahria');

--  22. SUPPLIER
INSERT INTO Supplier (name, contact_person, phone, email, address, is_active) VALUES
('Prime Meats Co.',         'Shahzad Bhatti', '+92-21-55000001','shahzad@primemeats.pk',   '14 SITE Industrial Area, Karachi',   TRUE),
('Fresh Farms Pvt Ltd',     'Rubina Akhtar',  '+92-42-55000002','rubina@freshfarms.pk',    '22 Raiwind Road, Lahore',            TRUE),
('Ocean Catch Seafood',     'Danish Naqvi',   '+92-21-55000003','danish@oceancatch.pk',    '3 Boat Basin, Clifton, Karachi',     TRUE),
('Golden Grain Supplies',   'Tariq Mehmood',  '+92-21-55000004','tariq@goldengrain.pk',    '5 Korangi Industrial Zone, Karachi', TRUE),
('Dairy Direct',            'Sobia Naeem',    '+92-42-55000005','sobia@dairydirect.pk',    '66 Model Town, Lahore',              TRUE),
('Sunrise Poultry',         'Kamran Zia',     '+92-42-55000006','kamran@sunrisepoultry.pk','88 Raiwind Road, Lahore',            TRUE),
('Japan Foods Import',      'Kenji Nakamura', '+92-21-55000007','kenji@japanfoods.pk',     '11 Clifton Block 2, Karachi',        TRUE),
('Pak Produce Hub',         'Amjad Hussain',  '+92-51-55000008','amjad@pakproduce.pk',     '22 G-10 Markaz, Islamabad',          TRUE),
('Capital Beverages',       'Fareeha Yousuf', '+92-51-55000009','fareeha@capbev.pk',       '5 Blue Area, Islamabad',             TRUE),
('Habib Spices & Dry Goods','Habib ur Rehman','+92-21-55000010','habib@habibspices.pk',    '77 Jodia Bazaar, Karachi',           TRUE);

--  23. PURCHASE_ORDER
INSERT INTO Purchase_Order (branch_id, supplier_id, status, total_cost, ordered_at, received_at, notes) VALUES
(1,  1,'received',12500.00,'2026-12-01 09:00:00','2026-12-02 11:00:00','Weekly beef patty and bacon order'),
(2,  6,'sent',    8000.00,'2026-12-05 10:00:00',NULL,                 'Urgent chicken breast restock'),
(4,  4,'received', 6000.00,'2026-12-01 08:00:00','2026-12-02 09:30:00','Pizza dough, sauce, and pasta'),
(7,  1,'received',15000.00,'2026-12-03 09:00:00','2026-12-04 10:00:00','Karahi chicken, mutton, beef shank'),
(7,  4,'received', 4200.00,'2026-12-03 09:00:00','2026-12-04 10:30:00','Basmati rice and lentils'),
(10, 7,'draft',   9000.00,'2026-12-06 14:00:00',NULL,                 'Salmon, tuna, nori sheets, sushi rice'),
(15, 3,'received',22000.00,'2026-12-02 08:00:00','2026-12-03 09:00:00','Hammour, tiger prawns, calamari, crab'),
(12, 8,'received', 3500.00,'2026-12-04 10:00:00','2026-12-05 09:00:00','Tortillas, black beans, guacamole'),
(17, 2,'sent',    7000.00,'2026-12-06 09:00:00',NULL,                 'Karahi chicken and mutton Bahria'),
(3,  5,'received', 4800.00,'2026-12-01 09:00:00','2026-12-02 10:00:00','Dairy items — butter, cream, cheese DHA');

--  24. PURCHASE_ORDER_ITEM
INSERT INTO Purchase_Order_Item (po_id, ingredient_id, quantity_ordered, unit_cost, quantity_received) VALUES
(1,  1, 100.000, 85.00,100.000),
(1, 29, 150.000, 25.00,150.000),
(2,  2,  30.000,180.00,   NULL),
(3,  9, 100.000, 35.00,100.000),
(3, 10,  25.000, 60.00, 25.000),
(3, 49,  15.000, 90.00, 15.000),
(4, 13,  30.000,280.00, 30.000),
(4, 15,  25.000,350.00, 25.000),
(4, 54,  12.000,420.00, 12.000),
(5, 14,  50.000, 65.00, 50.000),
(5, 55,  15.000, 80.00, 15.000),
(6, 17,  10.000,650.00,   NULL),
(6, 18,  20.000, 90.00,   NULL),
(6, 19,  80.000, 12.00,   NULL),
(6, 40,   6.000,900.00,   NULL),
(7, 38,  12.000,900.00, 12.000),
(7, 37,  15.000,700.00, 15.000),
(7, 39,   8.000,500.00,  8.000),
(8, 21,  80.000, 18.00, 80.000),
(8, 22,  12.000,120.00, 12.000),
(8, 51,   8.000,200.00,  8.000),
(9, 13,  25.000,280.00,   NULL),
(9, 15,  20.000,350.00,   NULL),
(10,11,  20.000,160.00, 20.000),
(10,50,  10.000,180.00, 10.000),
(10,33,   5.000,400.00,  5.000);

--  25. PROMO_CODE
INSERT INTO Promo_Code (code, discount_type, discount_value, min_order_amt, max_uses, used_count, start_date, end_date, is_active) VALUES
('WELCOME10', 'percentage',   10.00, 300.00, 500,  87,'2026-01-01 00:00:00','2027-12-31 23:59:59',TRUE),
('FLAT100',   'fixed_amount',100.00, 800.00, 200,  53,'2026-06-01 00:00:00','2027-06-30 23:59:59',TRUE),
('DESI20',    'percentage',   20.00,1000.00, 100,  34,'2026-11-01 00:00:00','2027-01-31 23:59:59',TRUE),
('SUSHI50',   'fixed_amount', 50.00, 700.00,  50,  12,'2026-12-01 00:00:00','2027-02-28 23:59:59',TRUE),
('GRILL15',   'percentage',   15.00,1500.00,  80,   9,'2026-12-01 00:00:00','2027-03-31 23:59:59',TRUE),
('SEAFOOD200','fixed_amount',200.00,2000.00,  30,   4,'2026-12-01 00:00:00','2027-02-28 23:59:59',TRUE),
('FREESHIP',  'fixed_amount', 60.00, 400.00,1000, 312,'2026-01-01 00:00:00','2027-12-31 23:59:59',TRUE),
('DESSERT25', 'percentage',   25.00, 500.00, 150,  28,'2026-11-15 00:00:00','2027-01-15 23:59:59',TRUE),
('BURGERWEEK','percentage',   12.00, 500.00, 300,  77,'2026-12-01 00:00:00','2026-12-31 23:59:59',TRUE),
('EXPIRED5',  'percentage',    5.00, 200.00,1000, 200,'2023-01-01 00:00:00','2023-12-31 23:59:59',FALSE);

--  26. ORDER
-- FIX: order 8 originally had address_id=NULL which violates NOT NULL constraint.
--      Customer 8 (Hina Chaudhry) has address_id=12. Using that.
INSERT INTO `Order` (customer_id, branch_id, address_id, promo_id, status, subtotal, discount_amt, delivery_fee, total_amount, placed_at, notes) VALUES
(1,  1,  1,  1,   'delivered',  550.00,  55.00, 50.00,  545.00,'2026-12-01 13:00:00',NULL),                              -- order 1
(2,  1,  3,  NULL,'delivered', 1100.00,   0.00, 60.00, 1160.00,'2026-12-01 14:30:00','Extra ketchup please'),            -- order 2
(3,  4,  5,  2,   'delivered',  850.00, 100.00, 55.00,  805.00,'2026-12-02 19:00:00',NULL),                              -- order 3
(5,  7,  7,  3,   'delivered', 1100.00, 220.00, 45.00,  925.00,'2026-12-03 20:00:00','Less spicy please'),               -- order 4
(4,  8,  6,  NULL,'delivered', 1200.00,   0.00, 50.00, 1250.00,'2026-12-04 12:30:00',NULL),                              -- order 5
(6,  12, 9,  4,   'delivered',  650.00,  50.00, 35.00,  635.00,'2026-12-04 18:00:00',NULL),                              -- order 6
(7,  1,  10, 1,   'delivered',  900.00,  90.00, 60.00,  870.00,'2026-12-05 13:15:00','No onions'),                       -- order 7
(8,  4,  12, NULL,'delivered',  700.00,   0.00, 55.00,  755.00,'2026-12-05 19:45:00',NULL),                              -- order 8 (addr 12 = Hina's home F-10)
(9,  15, 13, 6,   'delivered', 2500.00, 200.00, 45.00, 2345.00,'2026-12-05 20:00:00','Extra lemon'),                     -- order 9
(10, 10, 14, 4,   'delivered',  950.00,  50.00, 40.00,  940.00,'2026-12-05 20:30:00','Extra wasabi'),                    -- order 10
(11, 14, 15, 5,   'delivered', 1800.00, 270.00, 40.00, 1570.00,'2026-12-06 19:00:00','Medium rare steak'),               -- order 11
(13, 15, 17, 6,   'delivered', 4500.00, 200.00, 45.00, 4345.00,'2026-12-06 20:00:00','Celebration dinner — handle with care'), -- order 12
(2,  6,  3,  8,   'delivered',  980.00, 245.00, 50.00,  785.00,'2026-12-06 21:00:00',NULL),                              -- order 13
(14, 17, 19, 3,   'delivered', 2050.00, 410.00, 45.00, 1685.00,'2026-12-07 13:00:00','No chilli in nihari'),             -- order 14
(1,  3,  1,  9,   'delivered',  850.00, 102.00, 65.00,  813.00,'2026-12-07 14:00:00',NULL),                              -- order 15
(5,  10, 7,  NULL,'delivered', 1700.00,   0.00, 40.00, 1740.00,'2026-12-07 20:00:00',NULL),                              -- order 16
(12, 5,  16, 7,   'preparing',  700.00,  60.00, 55.00,  695.00,'2026-12-08 12:30:00',NULL),                              -- order 17
(15, 11, 20, NULL,'preparing',  750.00,   0.00, 45.00,  795.00,'2026-12-08 13:00:00',NULL),                              -- order 18
(3,  7,  5,  NULL,'confirmed', 1850.00,   0.00, 45.00, 1895.00,'2026-12-08 19:30:00','Extra naan x4'),                   -- order 19
(6,  12, 9,  1,   'pending',    620.00,  62.00, 35.00,  593.00,'2026-12-08 20:00:00',NULL),                              -- order 20
(16, 2,  21, NULL,'delivered',  620.00,   0.00, 60.00,  680.00,'2026-12-08 18:00:00',NULL),                              -- order 21 BH Gulshan
(17, 9,  22, NULL,'delivered', 1200.00,   0.00, 55.00, 1255.00,'2026-12-08 17:30:00',NULL),                              -- order 22 DF Johar Town
(18,13,  23, NULL,'delivered',  650.00,   0.00, 35.00,  685.00,'2026-12-08 16:45:00',NULL),                              -- order 23 W&R F-10
(19,16,  24, NULL,'delivered',  550.00,   0.00, 45.00,  595.00,'2026-12-08 16:00:00',NULL),                              -- order 24 BH Boat Basin
(20,18,  25, NULL,'delivered',  700.00,   0.00, 50.00,  750.00,'2026-12-08 15:30:00',NULL);                              -- order 25 PP Sadiqabad

--  27. ORDER_ITEM  (all item_ids corrected)
-- Reference:
--   item 1  = Classic Smash Burger (BH Clifton)
--   item 6  = Loaded Cheese Fries (BH Clifton)
--   item 27 = Margherita Pizza (PP Saddar)
--   item 28 = Pepperoni Feast (PP Saddar)
--   item 29 = BBQ Chicken Pizza (PP Saddar)
--   item 37 = Margherita Pizza (PP North Naz) — used for order 17
--   item 43 = Lotus Biscoff Cheesecake (Dessert Lab)
--   item 48 = Lotus Shake (Dessert Lab)
--   item 50 = Chicken Karahi (DF Gulberg)
--   item 56 = Seekh Kebab Platter (DF Gulberg)
--   item 59 = Tandoori Naan (DF Gulberg)
--   item 64 = Chicken Karahi (DF DHA Lahore) — order 5
--   item 68 = Tandoori Naan (DF DHA Lahore)
--   item 72 = Mixed Boti Platter (DF Johar Town) — order 14 2nd item
--   item 73 = Tandoori Naan (DF Johar Town)
--   item 77 = Dragon Roll (Sushi Spot)
--   item 78 = California Roll (Sushi Spot)
--   item 81 = Rainbow Roll (Sushi Spot)
--   item 91 = Chicken Burrito (W&R F-7)
--   item 99 = Chicken Burrito (W&R F-10)
--   item 100= Beef Taco (W&R F-10)
--   item 104= 250g Sirloin Steak (Grill Station)
--   item 111= Grilled Hammour (Seafood Harbour)
--   item 113= Lobster Thermidor (Seafood Harbour)
--   item 119= Classic Smash Burger (BH Boat Basin)
--   item 124= Chicken Karahi (DF Bahria) — order 14
--   item 126= Seekh Kebab Platter (DF Bahria)
--   item 128= Tandoori Naan (DF Bahria)
INSERT INTO Order_Item (order_id, item_id, quantity, unit_price, subtotal, selected_options, options_extra_total) VALUES
-- Order 1: BH Clifton — Classic Smash Burger
(1,   1, 1,  550.00,  550.00,'[{"option_id":1,"name":"Extra Patty","extra_price":150}]',          150.00),
-- Order 2: BH Clifton — Classic Smash Burger + Loaded Cheese Fries
(2,   1, 1,  550.00,  550.00,'[{"option_id":2,"name":"Extra Cheese Slice","extra_price":50}]',     50.00),
(2,   6, 1,  300.00,  300.00,NULL,                                                                  0.00),
-- Order 3: PP Saddar — Pepperoni Feast
(3,  28, 1,  850.00,  850.00,'[{"option_id":19,"name":"Large Size","extra_price":150}]',           150.00),
-- Order 4: DF Gulberg — Chicken Karahi
(4,  50, 1, 1100.00, 1100.00,'[{"option_id":24,"name":"Extra Naan","extra_price":80}]',             80.00),
-- Order 5: DF DHA Lahore — Chicken Karahi
(5,  64, 1, 1200.00, 1200.00,NULL,                                                                  0.00),
-- Order 6: Wrap & Roll F-7 — Chicken Burrito
(6,  91, 1,  650.00,  650.00,'[{"option_id":31,"name":"Add Guacamole","extra_price":80}]',          80.00),
-- Order 7: BH Clifton — BBQ Chicken Pizza
(7,  29, 1,  900.00,  900.00,'[{"option_id":21,"name":"Add Extra Chicken","extra_price":120}]',    120.00),
-- Order 8: PP Saddar — Margherita Pizza
(8,  27, 1,  700.00,  700.00,'[{"option_id":16,"name":"Thin Crust","extra_price":0}]',               0.00),
-- Order 9: Seafood Harbour — Grilled Hammour
(9, 111, 1, 2500.00, 2500.00,NULL,                                                                  0.00),
-- Order 10: Sushi Spot — Dragon Roll
(10, 77, 1,  950.00,  950.00,'[{"option_id":28,"name":"Extra Eel Sauce","extra_price":30}]',        30.00),
-- Order 11: Grill Station — 250g Sirloin Steak
(11,104, 1, 1800.00, 1800.00,'[{"option_id":36,"name":"Add Peppercorn Sauce","extra_price":80}]',   80.00),
-- Order 12: Seafood Harbour — Lobster Thermidor
(12,113, 1, 4500.00, 4500.00,NULL,                                                                  0.00),
-- Order 13: Dessert Lab — Lotus Biscoff Cheesecake + Lotus Shake
(13, 43, 1,  550.00,  550.00,NULL,                                                                  0.00),
(13, 48, 1,  480.00,  480.00,NULL,                                                                  0.00),
-- Order 14: DF Bahria — Seekh Kebab Platter + Chicken Karahi + Tandoori Naan
(14,126, 1, 1200.00, 1200.00,NULL,                                                                  0.00),
(14,124, 1,  750.00,  750.00,'[{"option_id":24,"name":"Less Spicy","extra_price":0}]',               0.00),
(14,128, 1,  100.00,  100.00,NULL,                                                                  0.00),
-- Order 15: BH DHA Karachi — Truffle Smash Burger
(15, 22, 1,  850.00,  850.00,'[{"option_id":10,"name":"No Onion","extra_price":0}]',                 0.00),
-- Order 16: Sushi Spot — Dragon Roll + California Roll
(16, 77, 1,  950.00,  950.00,NULL,                                                                  0.00),
(16, 78, 1,  750.00,  750.00,NULL,                                                                  0.00),
-- Order 17: PP North Nazimabad — Margherita Pizza (item 37)
(17, 37, 1,  700.00,  700.00,'[{"option_id":17,"name":"Stuffed Crust","extra_price":100}]',        100.00),
-- Order 18: Noodle Republic — Chicken Burrito W&R F-10 + Tandoori Naan DF Johar
--   (order 18 is at branch 11 Noodle Republic; items should be from menu 13)
(18, 84, 1,  650.00,  650.00,NULL,                                                                  0.00),
(18, 88, 1,  100.00,  100.00,NULL,                                                                  0.00),
-- Order 19: DF Gulberg — 2x Chicken Karahi + 2x Seekh Kebab Platter
(19, 50, 2, 1100.00, 2200.00,'[{"option_id":24,"name":"Extra Naan","extra_price":80}]',            160.00),
(19, 56, 2,  750.00, 1500.00,NULL,                                                                  0.00),
-- Order 20: Wrap & Roll F-7 — Chicken Burrito
(20, 91, 1,  650.00,  650.00,'[{"option_id":31,"name":"Add Guacamole","extra_price":80}]',          80.00),
(21, 16, 1,  620.00,  620.00,NULL,                                                                  0.00),
(22, 72, 1, 1200.00, 1200.00,NULL,                                                                  0.00),
(23, 99, 1,  650.00,  650.00,NULL,                                                                  0.00),
(24,119, 1,  550.00,  550.00,NULL,                                                                  0.00),
(25,130, 1,  700.00,  700.00,NULL,                                                                  0.00);

--  28. PAYMENT
INSERT INTO Payment (order_id, method, amount, status, transaction_ref, paid_at) VALUES
(1,  'online',  545.00,'completed','TXN-20241201-0001','2026-12-01 13:02:00'),
(2,  'card',   1160.00,'completed','TXN-20241201-0002','2026-12-01 14:32:00'),
(3,  'cash',    805.00,'completed',NULL,               '2026-12-02 19:45:00'),
(4,  'wallet',  925.00,'completed','WAL-20241203-0004','2026-12-03 20:01:00'),
(5,  'online', 1250.00,'completed','TXN-20241204-0005','2026-12-04 12:31:00'),
(6,  'card',    635.00,'completed','TXN-20241204-0006','2026-12-04 18:01:00'),
(7,  'online',  870.00,'completed','TXN-20241205-0007','2026-12-05 13:17:00'),
(8,  'cash',    755.00,'completed',NULL,               '2026-12-05 19:50:00'),
(9,  'card',   2345.00,'completed','TXN-20241205-0009','2026-12-05 20:02:00'),
(10, 'wallet',  940.00,'completed','WAL-20241205-0010','2026-12-05 20:32:00'),
(11, 'card',   1570.00,'completed','TXN-20241206-0011','2026-12-06 19:02:00'),
(12, 'online', 4345.00,'completed','TXN-20241206-0012','2026-12-06 20:01:00'),
(13, 'wallet',  785.00,'completed','WAL-20241206-0013','2026-12-06 21:01:00'),
(14, 'online', 1685.00,'completed','TXN-20241207-0014','2026-12-07 13:01:00'),
(15, 'card',    813.00,'completed','TXN-20241207-0015','2026-12-07 14:01:00'),
(16, 'wallet', 1740.00,'completed','WAL-20241207-0016','2026-12-07 20:01:00'),
(17, 'cash',    695.00,'pending',  NULL,               NULL),
(18, 'online',  795.00,'pending',  'TXN-20241208-0018',NULL),
(19, 'card',   1895.00,'pending',  'TXN-20241208-0019',NULL),
(20, 'wallet',  593.00,'pending',  'WAL-20241208-0020',NULL),
(21, 'card',    680.00,'completed','TXN-DEMO-0021',      '2026-12-08 18:05:00'),
(22, 'online', 1255.00,'completed','TXN-DEMO-0022',      '2026-12-08 17:35:00'),
(23, 'wallet',  685.00,'completed','WAL-DEMO-0023',      '2026-12-08 16:50:00'),
(24, 'cash',    595.00,'completed',NULL,                 '2026-12-08 16:05:00'),
(25, 'card',    750.00,'completed','TXN-DEMO-0025',      '2026-12-08 15:35:00');

--  29. REFUND
INSERT INTO Refund (payment_id, amount, reason, status, initiated_by, created_at, resolved_at) VALUES
(3,  805.00,'Customer received wrong order — full refund approved',           'approved',7, '2026-12-03 10:00:00','2026-12-03 11:00:00'),
(2,  200.00,'Item missing from order — partial refund',                       'approved',2, '2026-12-02 09:00:00','2026-12-02 10:30:00'),
(6,   50.00,'Incorrect promo discount applied at checkout',                   'pending', 17,'2026-12-05 14:00:00',NULL),
(9,  300.00,'Fish undercooked — customer complaint, partial refund approved', 'approved',20,'2026-12-06 10:00:00','2026-12-06 11:30:00'),
(12, 500.00,'Late delivery exceeded 90 minutes — partial refund',            'approved',20,'2026-12-07 09:00:00','2026-12-07 10:00:00'),
(14, 100.00,'Naan was stale — partial refund requested',                     'pending', 11,'2026-12-08 08:00:00',NULL);

--  30. COURIER
INSERT INTO Courier (user_id, vehicle_type, license_plate, is_available, rating) VALUES
(27,'bike',   'KHI-R-1001',TRUE, 4.75),
(28,'bicycle','KHI-F-2002',FALSE,4.50),
(29,'bike',   'KHI-J-3003',TRUE, 4.65),
(30,'bike',   'LHR-T-4004',TRUE, 4.80),
(31,'car',    'LHR-W-5005',TRUE, 4.70),
(32,'bike',   'ISB-I-6006',TRUE, 4.60),
(33,'car',    'KHI-S-7007',TRUE, 4.85),
(34,'bike',   'RWP-K-8008',TRUE, 4.55);

--  31. COURIER_ZONE
INSERT INTO Courier_Zone (courier_id, zone_id) VALUES
(1,1),(1,2),(1,6),
(2,2),(2,3),
(3,4),(3,7),
(4,8),(4,10),(4,9),
(5,9),(5,11),(5,12),
(6,13),(6,14),(6,15),(6,16),
(7,6),(7,1),(7,4),
(8,17),(8,18);

--  32. DELIVERY
INSERT INTO Delivery (order_id, courier_id, status, assigned_at, picked_up_at, delivered_at, delivery_notes) VALUES
(1,  1,'delivered','2026-12-01 13:05:00','2026-12-01 13:20:00','2026-12-01 13:45:00',NULL),
(2,  2,'delivered','2026-12-01 14:35:00','2026-12-01 14:50:00','2026-12-01 15:20:00',NULL),
(3,  1,'delivered','2026-12-02 19:05:00','2026-12-02 19:25:00','2026-12-02 19:55:00','Left at door as requested'),
(4,  4,'delivered','2026-12-03 20:05:00','2026-12-03 20:30:00','2026-12-03 21:00:00',NULL),
(5,  4,'delivered','2026-12-04 12:35:00','2026-12-04 12:55:00','2026-12-04 13:25:00',NULL),
(6,  6,'delivered','2026-12-04 18:05:00','2026-12-04 18:20:00','2026-12-04 18:45:00',NULL),
(7,  1,'delivered','2026-12-05 13:20:00','2026-12-05 13:35:00','2026-12-05 14:00:00',NULL),
(8,  1,'delivered','2026-12-05 19:50:00','2026-12-05 20:05:00','2026-12-05 20:35:00',NULL),
(9,  7,'delivered','2026-12-05 20:05:00','2026-12-05 20:25:00','2026-12-05 21:00:00','Handle with care — seafood'),
(10, 4,'delivered','2026-12-05 20:35:00','2026-12-05 20:55:00','2026-12-05 21:20:00',NULL),
(11, 6,'delivered','2026-12-06 19:05:00','2026-12-06 19:25:00','2026-12-06 19:55:00','Customer preferred medium rare'),
(12, 7,'delivered','2026-12-06 20:05:00','2026-12-06 20:30:00','2026-12-06 21:10:00','Large order — double-checked packaging'),
(13, 2,'delivered','2026-12-06 21:05:00','2026-12-06 21:20:00','2026-12-06 21:50:00',NULL),
(14, 8,'delivered','2026-12-07 13:05:00','2026-12-07 13:25:00','2026-12-07 13:55:00',NULL),
(15, 3,'delivered','2026-12-07 14:05:00','2026-12-07 14:20:00','2026-12-07 14:50:00',NULL),
(16, 4,'delivered','2026-12-07 20:05:00','2026-12-07 20:25:00','2026-12-07 21:00:00',NULL),
(17, 5,'assigned', '2026-12-08 12:35:00',NULL,NULL,NULL),
(18, 6,'assigned', '2026-12-08 13:05:00',NULL,NULL,NULL),
(21, 2,'delivered','2026-12-08 18:02:00','2026-12-08 18:15:00','2026-12-08 18:40:00',NULL),
(22, 5,'delivered','2026-12-08 17:32:00','2026-12-08 17:45:00','2026-12-08 18:10:00',NULL),
(23, 6,'delivered','2026-12-08 16:47:00','2026-12-08 17:00:00','2026-12-08 17:25:00',NULL),
(24, 1,'delivered','2026-12-08 16:02:00','2026-12-08 16:15:00','2026-12-08 16:45:00',NULL),
(25, 8,'delivered','2026-12-08 15:32:00','2026-12-08 15:50:00','2026-12-08 16:15:00',NULL);

--  33. FEEDBACK
INSERT INTO Feedback (order_id, customer_id, food_rating, delivery_rating, comment, submitted_at) VALUES
(1,  1, 5,5,'Perfect smash burger, arrived hot. Will order again!',            '2026-12-01 14:30:00'),
(2,  2, 4,4,'Great taste but one item was missing from the bag',               '2026-12-01 16:00:00'),
(3,  3, 5,4,'Pepperoni feast was incredible, delivery slightly delayed',       '2026-12-02 21:00:00'),
(4,  5, 5,5,'Best karahi in Lahore! Highly recommended.',                      '2026-12-03 22:00:00'),
(5,  4, 4,5,'Nihari was rich and flavourful, delivery was on time',            '2026-12-04 14:30:00'),
(6,  6, 5,5,'Burrito was fresh and massive, loved every bite!',                '2026-12-04 19:30:00'),
(7,  7, 5,5,'BBQ chicken pizza was amazing, packaging was great',              '2026-12-05 15:00:00'),
(8,  8, 3,4,'Pizza crust was a bit soggy but topping was good',                '2026-12-05 21:30:00'),
(9,  9, 3,4,'Hammour was slightly undercooked, refund requested',              '2026-12-05 22:00:00'),
(10,10, 5,4,'Dragon roll was excellent, delivery took a bit longer than usual','2026-12-05 22:30:00'),
(11,11, 5,5,'Steak cooked exactly as requested — medium rare. Superb!',        '2026-12-06 21:30:00'),
(12,13, 5,4,'Lobster was divine. Delivery was careful and professional.',      '2026-12-07 09:00:00'),
(13, 2, 5,5,'Lotus Biscoff cheesecake is a must-try. Absolutely stunning.',   '2026-12-06 23:00:00'),
(14,14, 4,5,'Seekh kebab platter was fresh, nihari was good but arrived cold','2026-12-07 15:00:00'),
(15, 1, 5,5,'Truffle smash burger worth every rupee!',                         '2026-12-07 16:00:00'),
(16, 5, 5,5,'Rainbow roll and volcano roll were both flawless',                '2026-12-07 22:30:00'),
(21,16, 5,5,'Burger was juicy and hot — Gulshan branch nailed it.',           '2026-12-08 19:00:00'),
(22,17, 4,5,'Karahi flavour spot on; naan could be softer.',                   '2026-12-08 18:30:00'),
(23,18, 5,4,'Burrito packed well; salsa on the side was perfect.',             '2026-12-08 17:15:00'),
(24,19, 5,5,'Classic smash at Boat Basin — consistent quality.',             '2026-12-08 16:30:00'),
(25,20, 4,5,'Pizza crust excellent; delivery was quick.',                      '2026-12-08 16:00:00');

--  34. NOTIFICATION
INSERT INTO Notification (recipient_type, recipient_id, title, message, channel, is_read, sent_at) VALUES
('customer', 1, 'Order Confirmed',        'Your order #1 has been confirmed and is being prepared.',        'push',  TRUE, '2026-12-01 13:01:00'),
('customer', 1, 'Out for Delivery',        'Your order #1 is on its way! Estimated arrival: 25 mins.',      'push',  TRUE, '2026-12-01 13:21:00'),
('customer', 2, 'Order Confirmed',         'Your order #2 has been confirmed.',                             'push',  TRUE, '2026-12-01 14:31:00'),
('customer', 3, 'Refund Approved',         'A full refund of PKR 805 for order #3 has been processed.',     'email', TRUE, '2026-12-03 11:01:00'),
('customer', 5, 'Order Confirmed',         'Your order #4 is being prepared at Desi Flames Gulberg.',       'in_app',TRUE, '2026-12-03 20:02:00'),
('customer', 6, 'Order Delivered',         'Your order #6 has been delivered. Enjoy your meal!',            'push',  TRUE, '2026-12-04 18:46:00'),
('customer', 7, 'Order Being Prepared',    'Your order #7 is now in the kitchen.',                          'push',  TRUE, '2026-12-05 13:16:00'),
('customer', 9, 'Partial Refund Approved', 'A partial refund of PKR 300 for order #9 has been approved.',  'email', TRUE, '2026-12-06 11:31:00'),
('customer',13, 'Order Delivered',         'Your Dessert Lab order #13 has been delivered!',                'push',  TRUE, '2026-12-06 21:51:00'),
('customer',12, 'Order is Being Prepared', 'Your pizza order #17 is now in the kitchen.',                   'push',  FALSE,'2026-12-08 12:31:00'),
('customer',15, 'Order Confirmed',         'Your order #18 has been confirmed at Noodle Republic.',         'sms',   FALSE,'2026-12-08 13:01:00'),
('customer', 3, 'Order Confirmed',         'Your order #19 has been confirmed at Desi Flames Gulberg.',     'push',  FALSE,'2026-12-08 19:31:00'),
('customer', 6, 'Order Pending',           'Your order #20 is pending confirmation.',                       'in_app',FALSE,'2026-12-08 20:01:00'),
('user',     4, 'Low Stock Alert',         'Chicken breast at Burger House Gulshan is below reorder level.','in_app',FALSE,NOW()),
('user',     7, 'Low Stock Alert',         'Pepperoni at Pizza Planet Saddar is critically low.',           'in_app',FALSE,NOW()),
('user',    11, 'Low Stock Alert',         'Beef shank at Desi Flames Gulberg has triggered reorder alert.','in_app',FALSE,NOW()),
('user',    15, 'Low Stock Alert',         'Tuna at Sushi Spot MM Alam is below minimum level.',            'in_app',FALSE,NOW()),
('user',     1, 'New Refund Request',      'Refund request (PKR 50) submitted for order #6.',               'email', TRUE, '2026-12-05 14:01:00'),
('user',     1, 'New Refund Request',      'Refund request (PKR 100) submitted for order #14.',             'email', FALSE,'2026-12-08 08:01:00'),
('user',     2, 'New Purchase Order',      'PO #2 for chicken breast has been sent to Sunrise Poultry.',    'in_app',TRUE, '2026-12-05 10:01:00');

--  35. STAFF_SCHEDULE
INSERT INTO Staff_Schedule (branch_id, user_id, shift_name, start_time, end_time, date, status, notes) VALUES
(1,  2, 'Morning','09:00:00','17:00:00','2026-12-06','completed',NULL),
(1,  3, 'Evening','15:00:00','23:00:00','2026-12-06','completed',NULL),
(1, 24, 'Morning','09:00:00','17:00:00','2026-12-06','completed',NULL),
(2,  4, 'Morning','10:00:00','18:00:00','2026-12-06','completed',NULL),
(2,  5, 'Evening','15:00:00','23:00:00','2026-12-06','completed',NULL),
(3,  6, 'Morning','10:00:00','18:00:00','2026-12-06','completed',NULL),
(4,  7, 'Morning','11:00:00','19:00:00','2026-12-06','completed',NULL),
(4,  8, 'Evening','16:00:00','23:30:00','2026-12-06','completed',NULL),
(4, 25, 'Morning','11:00:00','19:00:00','2026-12-06','completed',NULL),
(5,  9, 'Morning','11:00:00','19:00:00','2026-12-06','completed',NULL),
(6, 10, 'Evening','13:00:00','01:00:00','2026-12-06','completed',NULL),
(7, 11, 'Morning','08:00:00','16:00:00','2026-12-06','completed',NULL),
(7, 12, 'Evening','15:00:00','23:30:00','2026-12-06','completed',NULL),
(7, 26, 'Morning','08:00:00','16:00:00','2026-12-06','completed',NULL),
(8, 13, 'Morning','09:00:00','17:00:00','2026-12-06','completed',NULL),
(9, 14, 'Evening','14:00:00','23:00:00','2026-12-06','completed',NULL),
(10,15, 'Full Day','12:00:00','23:00:00','2026-12-07','completed',NULL),
(11,16, 'Full Day','11:00:00','23:00:00','2026-12-07','completed',NULL),
(12,17, 'Morning','10:00:00','18:00:00','2026-12-07','completed',NULL),
(13,18, 'Morning','10:00:00','18:00:00','2026-12-07','completed',NULL),
(14,19, 'Evening','14:00:00','00:00:00','2026-12-07','completed',NULL),
(15,20, 'Full Day','12:00:00','00:00:00','2026-12-07','completed',NULL),
(16,21, 'Full Day','10:00:00','23:30:00','2026-12-07','completed',NULL),
(7, 11, 'Morning','08:00:00','16:00:00','2026-12-08','scheduled',NULL),
(7, 26, 'Morning','08:00:00','16:00:00','2026-12-08','scheduled',NULL),
(7, 12, 'Evening','15:00:00','23:30:00','2026-12-08','scheduled',NULL),
(8, 13, 'Morning','09:00:00','17:00:00','2026-12-08','absent',   'Called in sick — cover arranged'),
(1,  2, 'Morning','09:00:00','17:00:00','2026-12-08','scheduled',NULL),
(4,  7, 'Morning','11:00:00','19:00:00','2026-12-08','scheduled',NULL),
(17,22, 'Full Day','09:00:00','23:00:00','2026-12-08','scheduled',NULL),
(18,23, 'Full Day','11:00:00','23:00:00','2026-12-08','scheduled',NULL);

--  36. PERFORMANCE_METRICS
INSERT INTO Performance_Metrics (branch_id, courier_id, metric_date, total_orders, completed_orders, cancelled_orders, total_revenue, avg_prep_time_min, avg_delivery_min, avg_rating) VALUES
(1,  NULL,'2026-12-01',22,20,2,11500.00,11.50,28.00,4.60),
(2,  NULL,'2026-12-01',15,14,1, 8200.00,10.80,25.00,4.50),
(4,  NULL,'2026-12-02',18,17,1, 9800.00,21.00,30.00,4.70),
(7,  NULL,'2026-12-03',30,28,2,22000.00,26.00,35.00,4.80),
(8,  NULL,'2026-12-04',12,12,0,14400.00,32.00,38.00,4.75),
(10, NULL,'2026-12-05',10, 9,1, 8500.00,16.00,27.00,4.85),
(12, NULL,'2026-12-04', 8, 8,0, 5080.00,11.00,22.00,4.90),
(15, NULL,'2026-12-05', 6, 5,1,12500.00,28.00,33.00,4.50),
(6,  NULL,'2026-12-06',14,14,0, 6860.00,10.00,20.00,4.95),
(3,  NULL,'2026-12-07', 9, 9,0, 7650.00,13.00,29.00,4.80),
(14, NULL,'2026-12-06',11,10,1,19800.00,30.00,32.00,4.70),
(11, NULL,'2026-12-07', 7, 7,0, 4900.00,15.00,26.00,4.75),
(17, NULL,'2026-12-07',16,15,1,14200.00,27.00,36.00,4.65),
(18, NULL,'2026-12-07',10, 9,1, 7200.00,20.00,31.00,4.60),
(NULL,1,'2026-12-01', 8, 8,0,0.00,0.00,26.00,4.75),
(NULL,2,'2026-12-01', 6, 5,1,0.00,0.00,30.00,4.50),
(NULL,3,'2026-12-07', 5, 5,0,0.00,0.00,28.00,4.65),
(NULL,4,'2026-12-03',10,10,0,0.00,0.00,32.00,4.80),
(NULL,5,'2026-12-04', 5, 5,0,0.00,0.00,24.00,4.70),
(NULL,6,'2026-12-04', 7, 7,0,0.00,0.00,22.00,4.60),
(NULL,7,'2026-12-05', 6, 5,1,0.00,0.00,35.00,4.85),
(NULL,8,'2026-12-07', 4, 4,0,0.00,0.00,34.00,4.55);

-- ============================================================
-- POST-SEED: anchor demo timestamps to LOAD TIME (not fixed 2026-12)
-- Ensures automation, branch filters, and schedules stay coherent after reload.
-- ============================================================
UPDATE `Order` SET placed_at = DATE_ADD(DATE_SUB(CURDATE(), INTERVAL (17 - order_id) DAY), INTERVAL (11 + order_id) HOUR)
WHERE order_id BETWEEN 1 AND 16;

UPDATE `Order` SET placed_at = DATE_SUB(NOW(), INTERVAL (4 + (20 - order_id)) HOUR)
WHERE order_id BETWEEN 17 AND 20;

UPDATE `Order` SET placed_at = DATE_ADD(DATE_SUB(CURDATE(), INTERVAL (26 - order_id) DAY), INTERVAL 16 HOUR)
WHERE order_id BETWEEN 21 AND 25;

UPDATE `Order` SET updated_at = GREATEST(placed_at, COALESCE(updated_at, placed_at));

UPDATE Payment p JOIN `Order` o ON o.order_id = p.order_id
SET p.paid_at = CASE
    WHEN p.status IN ('completed','refunded') THEN DATE_ADD(o.placed_at, INTERVAL 5 MINUTE)
    ELSE NULL
END;

UPDATE Delivery d JOIN `Order` o ON o.order_id = d.order_id
SET d.assigned_at = DATE_ADD(o.placed_at, INTERVAL 5 MINUTE),
    d.picked_up_at = CASE WHEN d.status = 'delivered' THEN DATE_ADD(o.placed_at, INTERVAL 20 MINUTE) ELSE d.picked_up_at END,
    d.delivered_at = CASE WHEN d.status = 'delivered' THEN DATE_ADD(o.placed_at, INTERVAL 50 MINUTE) ELSE d.delivered_at END;

UPDATE Feedback f JOIN `Order` o ON o.order_id = f.order_id
SET f.submitted_at = DATE_ADD(o.placed_at, INTERVAL 90 MINUTE);

UPDATE Staff_Schedule SET `date` = DATE_SUB(CURDATE(), INTERVAL (assignment_id % 7) DAY);

UPDATE Refund SET created_at = DATE_SUB(NOW(), INTERVAL 4 DAY), resolved_at = DATE_SUB(NOW(), INTERVAL 3 DAY) WHERE status = 'approved';
UPDATE Refund SET created_at = DATE_SUB(NOW(), INTERVAL 36 HOUR), resolved_at = NULL WHERE status = 'pending';

UPDATE Purchase_Order SET ordered_at = DATE_SUB(NOW(), INTERVAL (10 + po_id) DAY),
  received_at = CASE WHEN status = 'received' THEN DATE_SUB(NOW(), INTERVAL (8 + po_id) DAY) ELSE received_at END;

UPDATE Performance_Metrics SET metric_date = DATE_SUB(CURDATE(), INTERVAL 2 DAY) WHERE branch_id IS NOT NULL;
UPDATE Performance_Metrics SET metric_date = DATE_SUB(CURDATE(), INTERVAL 3 DAY) WHERE branch_id IS NULL;

UPDATE Notification SET sent_at = DATE_SUB(NOW(), INTERVAL (MOD(notif_id, 9) + 1) DAY) WHERE sent_at IS NOT NULL;

UPDATE Courier c
SET rating = COALESCE((
    SELECT ROUND(AVG(f.delivery_rating), 2)
    FROM Delivery d
    JOIN Feedback f ON f.order_id = d.order_id
    WHERE d.courier_id = c.courier_id
), rating);
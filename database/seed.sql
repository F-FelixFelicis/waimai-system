-- ============================================================
-- Waimai Management System - Sample Test Data
-- ============================================================

SET NAMES utf8mb4;
USE takeout_management;

-- Password for all users/merchants: "123456"
-- Hashed with bcrypt (cost factor 12)

-- 1. Customers (5 users)
INSERT INTO Customer (phone, password_hash, nickname, address, account_status) VALUES
('13800138001', '$2b$12$6f2uiR53Qp.eJbxEQGTOUugSavSV8BBO70Wlo0xb9rRHzNSVvIL1.', 'Zhang San', 'Wangjing SOHO A-1201, Chaoyang, Beijing', 1),
('13800138002', '$2b$12$cU5LC6t5kHMO8RsK0d7PpuYZuMeuWL.tk1KH9dE4lukBCPbZCHcYe', 'Li Si', 'Zhangjiang Hi-Tech Park B-501, Pudong, Shanghai', 1),
('13800138003', '$2b$12$.691FCXl/AIWfKzYi6WoVusAvT33yCeqBUq/u572W/rNrTGE.fQlW', 'Wang Wu', 'Zhujiang New Town IFC 3801, Tianhe, Guangzhou', 1),
('13800138004', '$2b$12$xuCCvnz9eRkECCHVUBmeZ.X8aSTTC.pQucpHlTIPQnRPVoUCsDe1K', 'Zhao Liu', 'Tencent Building 1502, Nanshan, Shenzhen', 1),
('13800138005', '$2b$12$bFFfQnJ.BsU9bdRMoBGldegkmR3m/9GBp8zEepesVVZyE.LlCTo9O', 'Test User', 'Software Park B-302, Qiantang, Hangzhou', 1);

-- 2. Merchants (6 stores)
INSERT INTO Merchant (store_name, contact_name, contact_phone, store_address, business_hours, audit_status, password_hash) VALUES
('Hao Chi Restaurant', 'Boss Liu', '13900139001', '100 Wangjing Street, Chaoyang, Beijing', '09:00-22:00', 1, '$2b$12$OARuDdzI6wVhEjaLHA5bqOn9yoUaFaDWySDxwKfqSLZgNVMHn.N7G'),
('Cantonese Kitchen', 'Manager Chen', '13900139002', '200 Lujiazui Financial City, Pudong, Shanghai', '10:00-21:30', 1, '$2b$12$W32KUGyyea0bWKRMfwJ37uXZs1/XNn.7xwt53k7FmyyG8Snn6v9xu'),
('Sichuan Flavors', 'Boss Zhou', '13900139003', '300 Tiyu West Road, Tianhe, Guangzhou', '10:30-23:00', 1, '$2b$12$Si/RCeLdUbv1jNW1cWQseeslQfjaWRzPLoJXjcIsex8AYisX/AS2C'),
('Japanese House', 'Manager Lin', '13900139004', 'B1-50 Coastal City Mall, Nanshan, Shenzhen', '11:00-21:00', 1, '$2b$12$653GugPSMo7ZZHVGvKjfF.1lzR7Zc9YmsIA3dg2T457rMqZD/F/iG'),
('Lanzhou Noodles', 'Boss Ma', '13900139005', '500 Xuelin Street, Qiantang, Hangzhou', '08:00-20:30', 0, '$2b$12$6D94ohXLbvGnxQEf0ZyTTegdzYmo6FdT8b/EBROAF3kJDkcyJpqJO'),
('Bakery House', 'Manager Zhao', '13900139006', '58 Zhongguancun Street, Haidian, Beijing', '07:30-20:00', 2, '$2b$12$vYtKOwzOVFnn/nYlD3Fey.yefsh.TpjPBjvhh1MVfV/7mnrd6v9oa');

-- 3. Dishes (24 dishes)
INSERT INTO Dish (merchant_id, dish_name, price, category, description, image_url, sale_status) VALUES
-- Hao Chi Restaurant (1) - Chinese fast food
(1, 'Kung Pao Chicken', 28.00, 'Hot Dish', 'Classic Sichuan Kung Pao chicken with peanuts, mildly spicy', '/images/gongbao.jpg', 1),
(1, 'Mapo Tofu', 22.00, 'Hot Dish', 'Authentic Sichuan mapo tofu, spicy and fragrant', '/images/mapo.jpg', 1),
(1, 'Egg Fried Rice', 15.00, 'Staple', 'Golden egg fried rice with scallions', '/images/chaofan.jpg', 1),
(1, 'Hot & Sour Soup', 12.00, 'Soup', 'Appetizing hot and sour soup with tofu and egg', '/images/suanla.jpg', 1),
(1, 'Stir-Fried Vegetables', 18.00, 'Vegetable', 'Fresh seasonal vegetables, light and refreshing', '/images/shucai.jpg', 1),
(1, 'Braised Pork Belly', 35.00, 'Hot Dish', 'Classic braised pork belly, melts in your mouth', '/images/hongshao.jpg', 0),

-- Cantonese Kitchen (2)
(2, 'White Cut Chicken', 38.00, 'Signature', 'Authentic Cantonese poached chicken, tender and smooth', '/images/baiqie.jpg', 1),
(2, 'BBQ Pork Rice', 25.00, 'Staple', 'Honey-glazed char siu with rice, classic Cantonese fast food', '/images/chashao.jpg', 1),
(2, 'Shrimp Dumplings', 28.00, 'Dim Sum', 'Crystal-clear shrimp dumplings, thin skin and rich filling', '/images/xiajiao.jpg', 1),
(2, 'Rice Noodle Roll', 15.00, 'Dim Sum', 'Smooth rice noodle rolls with special soy sauce', '/images/changfen.jpg', 1),
(2, 'Claypot Rice', 32.00, 'Staple', 'Cured meat claypot rice with crispy rice crust', '/images/baozai.jpg', 1),
(2, 'Roast Goose', 45.00, 'Signature', 'Crispy skin roast goose, a famous Cantonese dish', '/images/shaoe.jpg', 1),

-- Sichuan Flavors (3)
(3, 'Boiled Fish', 48.00, 'Signature', 'Spicy boiled fish fillets with bean sprouts', '/images/shuizhu.jpg', 1),
(3, 'Twice-Cooked Pork', 30.00, 'Hot Dish', 'Classic twice-cooked pork with garlic sprouts', '/images/huiguo.jpg', 1),
(3, 'Dan Dan Noodles', 18.00, 'Staple', 'Chengdu dan dan noodles with minced pork and sesame paste', '/images/dandan.jpg', 1),
(3, 'Pickled Fish', 52.00, 'Signature', 'Sour and fresh pickled fish soup, flavorful and tasty', '/images/suancai.jpg', 1),
(3, 'Spicy Chicken', 35.00, 'Hot Dish', 'Deep-fried chicken chunks stir-fried with dried chilies', '/images/lazi.jpg', 0),

-- Japanese House (4)
(4, 'Salmon Sashimi', 58.00, 'Sashimi', 'Fresh Norwegian salmon thick-cut sashimi', '/images/sanwen.jpg', 1),
(4, 'Eel Rice', 45.00, 'Staple', 'Grilled eel over rice with rich sweet soy glaze', '/images/manyu.jpg', 1),
(4, 'Tempura', 38.00, 'Fried', 'Crispy tempura prawns with special dipping sauce', '/images/tianfu.jpg', 1),
(4, 'Tonkotsu Ramen', 35.00, 'Noodle', 'Rich pork bone broth with soft-boiled egg and chashu', '/images/lamian.jpg', 1),
(4, 'Sushi Platter', 68.00, 'Sushi', 'Assorted 8-piece nigiri sushi, freshly made', '/images/shouji.jpg', 1),
(4, 'Miso Soup', 12.00, 'Soup', 'Japanese miso soup with tofu and seaweed', '/images/wzeng.jpg', 1);

-- 4. Orders (8 sample orders)
INSERT INTO `Order` (customer_id, merchant_id, total_amount, delivery_address, order_status, created_at) VALUES
(1, 1, 65.00, 'Wangjing SOHO A-1201, Chaoyang, Beijing', 'completed', '2026-06-08 11:30:00'),
(1, 2, 63.00, 'Wangjing SOHO A-1201, Chaoyang, Beijing', 'completed', '2026-06-09 12:15:00'),
(2, 1, 37.00, 'Zhangjiang Hi-Tech Park B-501, Pudong, Shanghai', 'delivering', '2026-06-10 10:00:00'),
(2, 3, 96.00, 'Zhangjiang Hi-Tech Park B-501, Pudong, Shanghai', 'pending', '2026-06-10 12:30:00'),
(3, 2, 53.00, 'Zhujiang New Town IFC 3801, Tianhe, Guangzhou', 'accepted', '2026-06-10 11:45:00'),
(3, 4, 103.00, 'Zhujiang New Town IFC 3801, Tianhe, Guangzhou', 'completed', '2026-06-09 18:00:00'),
(5, 1, 50.00, 'Software Park B-302, Qiantang, Hangzhou', 'pending', '2026-06-10 13:00:00'),
(5, 4, 93.00, 'Software Park B-302, Qiantang, Hangzhou', 'pending', '2026-06-10 13:05:00');

-- 5. Order items
INSERT INTO OrderItem (order_id, dish_id, dish_name, price, quantity) VALUES
-- Order 1: Kung Pao Chicken(28) + Mapo Tofu(22) + Egg Fried Rice(15) = 65
(1, 1, 'Kung Pao Chicken', 28.00, 1),
(1, 2, 'Mapo Tofu', 22.00, 1),
(1, 3, 'Egg Fried Rice', 15.00, 1),
-- Order 2: White Cut Chicken(38) + BBQ Pork Rice(25) = 63
(2, 7, 'White Cut Chicken', 38.00, 1),
(2, 8, 'BBQ Pork Rice', 25.00, 1),
-- Order 3: Mapo Tofu(22) + Egg Fried Rice(15) = 37
(3, 2, 'Mapo Tofu', 22.00, 1),
(3, 3, 'Egg Fried Rice', 15.00, 1),
-- Order 4: Boiled Fish(48) + Twice-Cooked Pork(30) + Dan Dan Noodles(18) = 96
(4, 13, 'Boiled Fish', 48.00, 1),
(4, 14, 'Twice-Cooked Pork', 30.00, 1),
(4, 15, 'Dan Dan Noodles', 18.00, 1),
-- Order 5: BBQ Pork Rice(25) + Shrimp Dumplings(28) = 53
(5, 8, 'BBQ Pork Rice', 25.00, 1),
(5, 9, 'Shrimp Dumplings', 28.00, 1),
-- Order 6: Salmon Sashimi(58) + Eel Rice(45) = 103
(6, 19, 'Salmon Sashimi', 58.00, 1),
(6, 20, 'Eel Rice', 45.00, 1),
-- Order 7: Kung Pao Chicken(28) + Mapo Tofu(22) = 50
(7, 1, 'Kung Pao Chicken', 28.00, 1),
(7, 2, 'Mapo Tofu', 22.00, 1),
-- Order 8: Salmon Sashimi(58) + Tonkotsu Ramen(35) = 93
(8, 19, 'Salmon Sashimi', 58.00, 1),
(8, 22, 'Tonkotsu Ramen', 35.00, 1);

-- 6. Cart items
INSERT INTO Cart (customer_id, dish_id, merchant_id, quantity) VALUES
(1, 1, 1, 2),
(1, 3, 1, 1),
(2, 7, 2, 1),
(2, 9, 2, 2),
(5, 1, 1, 1),
(5, 2, 1, 1),
(5, 4, 1, 1);

-- 7. Order status logs
INSERT INTO merchant_order_log (order_id, merchant_id, action_type, old_status, new_status) VALUES
(1, 1, 'STATUS_CHANGE', 'pending', 'accepted'),
(1, 1, 'STATUS_CHANGE', 'accepted', 'delivering'),
(1, 1, 'STATUS_CHANGE', 'delivering', 'completed'),
(2, 2, 'STATUS_CHANGE', 'pending', 'accepted'),
(2, 2, 'STATUS_CHANGE', 'accepted', 'delivering'),
(2, 2, 'STATUS_CHANGE', 'delivering', 'completed'),
(3, 1, 'STATUS_CHANGE', 'pending', 'accepted'),
(3, 1, 'STATUS_CHANGE', 'accepted', 'delivering'),
(5, 2, 'STATUS_CHANGE', 'pending', 'accepted'),
(6, 4, 'STATUS_CHANGE', 'pending', 'accepted'),
(6, 4, 'STATUS_CHANGE', 'accepted', 'delivering'),
(6, 4, 'STATUS_CHANGE', 'delivering', 'completed');

-- ============================================================
-- Waimai Management System - Database Initialization
-- MySQL 8.0+ / InnoDB / utf8mb4
-- ============================================================

SET NAMES utf8mb4;

-- 1. Create database
DROP DATABASE IF EXISTS takeout_management;
CREATE DATABASE takeout_management
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_0900_ai_ci;

USE takeout_management;

-- ============================================================
-- 2. Core Tables (6 tables)
-- ============================================================

-- 2.1 Customer
CREATE TABLE Customer (
  customer_id   BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  phone         VARCHAR(11)     NOT NULL,
  password_hash VARCHAR(128)    NOT NULL,
  nickname      VARCHAR(30)     NULL,
  address       VARCHAR(200)    NULL,
  account_status TINYINT        NOT NULL DEFAULT 1,
  created_at    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (customer_id),
  UNIQUE KEY uk_phone (phone),
  CONSTRAINT chk_customer_phone   CHECK (phone REGEXP '^[0-9]{11}$'),
  CONSTRAINT chk_customer_status  CHECK (account_status IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.2 Merchant
CREATE TABLE Merchant (
  merchant_id    BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  store_name     VARCHAR(50)     NOT NULL,
  contact_name   VARCHAR(20)     NOT NULL,
  contact_phone  VARCHAR(11)     NOT NULL,
  store_address  VARCHAR(200)    NOT NULL,
  business_hours VARCHAR(50)     NULL,
  audit_status   TINYINT         NOT NULL DEFAULT 0,
  password_hash  VARCHAR(128)    NOT NULL,
  created_at     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (merchant_id),
  KEY idx_status (audit_status),
  CONSTRAINT chk_merchant_phone   CHECK (contact_phone REGEXP '^[0-9]{11}$'),
  CONSTRAINT chk_merchant_status  CHECK (audit_status IN (0, 1, 2))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.3 Dish
CREATE TABLE Dish (
  dish_id     BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  merchant_id BIGINT UNSIGNED NOT NULL,
  dish_name   VARCHAR(50)     NOT NULL,
  price       DECIMAL(8,2)    NOT NULL,
  category    VARCHAR(20)     NULL,
  description TEXT            NULL,
  image_url   VARCHAR(200)    NULL,
  sale_status TINYINT         NOT NULL DEFAULT 1,
  created_at  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (dish_id),
  KEY idx_merchant_status_category (merchant_id, sale_status, category),
  CONSTRAINT fk_dish_merchant
    FOREIGN KEY (merchant_id) REFERENCES Merchant (merchant_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_dish_price   CHECK (price >= 0),
  CONSTRAINT chk_dish_status  CHECK (sale_status IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.4 Order
CREATE TABLE `Order` (
  order_id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  customer_id      BIGINT UNSIGNED NOT NULL,
  merchant_id      BIGINT UNSIGNED NOT NULL,
  total_amount     DECIMAL(10,2)   NOT NULL,
  delivery_address VARCHAR(200)    NOT NULL,
  order_status     VARCHAR(20)     NOT NULL DEFAULT 'pending',
  created_at       DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  completed_at     DATETIME        NULL,
  PRIMARY KEY (order_id),
  KEY idx_user_time      (customer_id, created_at),
  KEY idx_merchant_status (merchant_id, order_status),
  CONSTRAINT fk_order_customer
    FOREIGN KEY (customer_id) REFERENCES Customer (customer_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_order_merchant
    FOREIGN KEY (merchant_id) REFERENCES Merchant (merchant_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_order_amount  CHECK (total_amount >= 0),
  CONSTRAINT chk_order_status  CHECK (order_status IN
    ('pending','accepted','delivering','completed','cancelled'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.5 OrderItem
CREATE TABLE OrderItem (
  item_id    BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  order_id   BIGINT UNSIGNED NOT NULL,
  dish_id    BIGINT UNSIGNED NOT NULL,
  dish_name  VARCHAR(50)     NOT NULL COMMENT 'snapshot of dish name at order time',
  price      DECIMAL(8,2)    NOT NULL COMMENT 'snapshot of unit price at order time',
  quantity   INT             NOT NULL DEFAULT 1,
  PRIMARY KEY (item_id),
  KEY idx_item_order (order_id),
  CONSTRAINT fk_item_order
    FOREIGN KEY (order_id) REFERENCES `Order`(order_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT chk_item_quantity CHECK (quantity > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.6 Cart
CREATE TABLE Cart (
  cart_id     BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  customer_id BIGINT UNSIGNED NOT NULL,
  dish_id     BIGINT UNSIGNED NOT NULL,
  merchant_id BIGINT UNSIGNED NOT NULL,
  quantity    INT             NOT NULL DEFAULT 1,
  added_at    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (cart_id),
  UNIQUE KEY uk_user_dish (customer_id, dish_id),
  KEY idx_cart_merchant (merchant_id),
  CONSTRAINT fk_cart_customer
    FOREIGN KEY (customer_id) REFERENCES Customer (customer_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_cart_dish
    FOREIGN KEY (dish_id) REFERENCES Dish (dish_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_cart_merchant
    FOREIGN KEY (merchant_id) REFERENCES Merchant (merchant_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_cart_quantity CHECK (quantity > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2.7 Order status log
CREATE TABLE IF NOT EXISTS merchant_order_log (
  log_id      BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  order_id    BIGINT UNSIGNED NOT NULL,
  merchant_id BIGINT UNSIGNED NOT NULL,
  action_type VARCHAR(30)     NOT NULL,
  old_status  VARCHAR(20)     NULL,
  new_status  VARCHAR(20)     NULL,
  log_time    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (log_id),
  KEY idx_log_order (order_id),
  KEY idx_log_merchant (merchant_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 3. Views (3 views)
-- ============================================================

-- 3.1 v_merchant_pending_orders
CREATE VIEW v_merchant_pending_orders AS
SELECT
    o.order_id,
    o.merchant_id,
    c.nickname       AS customer_name,
    c.phone          AS customer_phone,
    o.total_amount,
    o.delivery_address,
    o.created_at
FROM `Order` o
JOIN Customer c ON o.customer_id = c.customer_id
WHERE o.order_status = 'pending';

-- 3.2 v_active_merchant_dishes
CREATE VIEW v_active_merchant_dishes AS
SELECT
    m.merchant_id,
    m.store_name     AS merchant_name,
    m.business_hours,
    d.dish_id,
    d.dish_name,
    d.price,
    d.category,
    d.description,
    d.image_url
FROM Merchant m
JOIN Dish d ON m.merchant_id = d.merchant_id
WHERE m.audit_status = 1
  AND d.sale_status  = 1;

-- 3.3 v_customer_order_summary
CREATE VIEW v_customer_order_summary AS
SELECT
    c.customer_id,
    c.nickname                              AS customer_name,
    c.phone,
    COUNT(o.order_id)                       AS total_orders,
    COALESCE(SUM(o.total_amount), 0)        AS total_spent,
    COALESCE(AVG(o.total_amount), 0)        AS avg_order_amount,
    MAX(o.created_at)                       AS last_order_time,
    SUM(CASE WHEN o.order_status = 'completed'  THEN 1 ELSE 0 END) AS completed_orders,
    SUM(CASE WHEN o.order_status = 'cancelled'  THEN 1 ELSE 0 END) AS cancelled_orders
FROM Customer c
LEFT JOIN `Order` o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.nickname, c.phone;

-- ============================================================
-- 4. Stored Procedures (2 procedures)
-- ============================================================

DELIMITER $$

-- 4.1 sp_create_order
CREATE PROCEDURE sp_create_order(
    IN  p_customer_id  BIGINT UNSIGNED,
    IN  p_merchant_id  BIGINT UNSIGNED,
    IN  p_address      VARCHAR(200),
    OUT p_order_id     BIGINT UNSIGNED,
    OUT p_status_code  INT
)
BEGIN
    DECLARE v_total DECIMAL(10,2) DEFAULT 0;
    DECLARE v_count INT DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_order_id   = 0;
        SET p_status_code = -1;
    END;

    START TRANSACTION;

    SELECT COUNT(*), COALESCE(SUM(d.price * c.quantity), 0)
    INTO   v_count, v_total
    FROM   Cart c
    JOIN   Dish d ON c.dish_id = d.dish_id
    WHERE  c.customer_id = p_customer_id
      AND  c.merchant_id = p_merchant_id
      AND  d.sale_status = 1;

    IF v_count = 0 THEN
        SET p_order_id    = 0;
        SET p_status_code = 1;
        ROLLBACK;
    ELSE
        INSERT INTO `Order`(customer_id, merchant_id, total_amount, delivery_address)
        VALUES (p_customer_id, p_merchant_id, v_total, p_address);

        SET p_order_id    = LAST_INSERT_ID();
        SET p_status_code = 0;

        -- Copy cart items to order items as snapshot
        INSERT INTO OrderItem (order_id, dish_id, dish_name, price, quantity)
        SELECT p_order_id, c.dish_id, d.dish_name, d.price, c.quantity
        FROM Cart c
        JOIN Dish d ON c.dish_id = d.dish_id
        WHERE c.customer_id = p_customer_id
          AND c.merchant_id = p_merchant_id;

        DELETE FROM Cart
        WHERE customer_id = p_customer_id
          AND merchant_id = p_merchant_id;

        COMMIT;
    END IF;
END $$

-- 4.2 sp_update_order_status
CREATE PROCEDURE sp_update_order_status(
    IN  p_order_id    BIGINT UNSIGNED,
    IN  p_merchant_id BIGINT UNSIGNED,
    IN  p_new_status  VARCHAR(20),
    OUT p_result_code INT
)
BEGIN
    DECLARE v_cur_status VARCHAR(20) DEFAULT '';
    DECLARE v_owner_id   BIGINT UNSIGNED DEFAULT 0;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN ROLLBACK; SET p_result_code = -1; END;

    START TRANSACTION;

    SELECT order_status, merchant_id
    INTO   v_cur_status, v_owner_id
    FROM   `Order`
    WHERE  order_id = p_order_id
    FOR UPDATE;

    IF v_owner_id <> p_merchant_id THEN
        SET p_result_code = 1; ROLLBACK;
    ELSEIF v_cur_status IN ('completed','cancelled') THEN
        SET p_result_code = 2; ROLLBACK;
    ELSE
        UPDATE `Order`
        SET order_status  = p_new_status,
            completed_at  = IF(p_new_status = 'completed', NOW(), completed_at)
        WHERE order_id = p_order_id;

        -- Log is auto-recorded by tri_order_status_log trigger

        SET p_result_code = 0;
        COMMIT;
    END IF;
END $$

DELIMITER ;

-- ============================================================
-- 5. Triggers (2 triggers)
-- ============================================================

DELIMITER $$

-- 5.1 tri_update_cart_time
CREATE TRIGGER tri_update_cart_time
BEFORE UPDATE ON Cart
FOR EACH ROW
BEGIN
    IF NEW.quantity <> OLD.quantity THEN
        SET NEW.updated_at = NOW();
    END IF;
END $$

-- 5.2 tri_order_status_log
CREATE TRIGGER tri_order_status_log
AFTER UPDATE ON `Order`
FOR EACH ROW
BEGIN
    IF OLD.order_status <> NEW.order_status THEN
        INSERT INTO merchant_order_log (order_id, merchant_id, action_type, old_status, new_status)
        VALUES (NEW.order_id, NEW.merchant_id, 'STATUS_CHANGE', OLD.order_status, NEW.order_status);
    END IF;
END $$

DELIMITER ;

-- Run once after Part 2 on an existing MySQL database.
ALTER TABLE customers
    MODIFY email VARCHAR(254) NULL,
    ADD COLUMN phone VARCHAR(30) NULL,
    ADD COLUMN address VARCHAR(300) NULL;

ALTER TABLE sandwiches
    ADD COLUMN calories INT NOT NULL DEFAULT 0,
    ADD COLUMN category VARCHAR(50) NOT NULL DEFAULT 'Other';

ALTER TABLE resources
    ADD COLUMN unit VARCHAR(30) NOT NULL DEFAULT 'each';

ALTER TABLE promotions
    ADD COLUMN expiration_date DATE NULL;

ALTER TABLE payments
    ADD COLUMN transaction_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    ADD COLUMN provider VARCHAR(50) NULL,
    ADD COLUMN reference VARCHAR(100) NULL,
    ADD COLUMN last_four VARCHAR(4) NULL;

ALTER TABLE orders
    MODIFY order_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ADD COLUMN tracking_number VARCHAR(36) NULL,
    ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'pending',
    ADD COLUMN order_type VARCHAR(20) NOT NULL DEFAULT 'takeout',
    ADD COLUMN total_price DECIMAL(10,2) NOT NULL DEFAULT 0;

UPDATE orders SET tracking_number = UUID() WHERE tracking_number IS NULL;
ALTER TABLE orders
    MODIFY tracking_number VARCHAR(36) NOT NULL,
    ADD UNIQUE INDEX uq_orders_tracking_number (tracking_number);

ALTER TABLE order_details ADD COLUMN unit_price DECIMAL(10,2) NOT NULL DEFAULT 0;
UPDATE order_details d
JOIN sandwiches s ON s.id = d.sandwich_id
SET d.unit_price = s.price;

UPDATE orders o
LEFT JOIN (
    SELECT order_id, SUM(amount * unit_price) AS subtotal
    FROM order_details GROUP BY order_id
) d ON d.order_id = o.id
LEFT JOIN promotions p ON p.id = o.promotion_id
SET o.total_price = ROUND(COALESCE(d.subtotal, 0) * (1 - COALESCE(p.discount_percent, 0) / 100), 2);

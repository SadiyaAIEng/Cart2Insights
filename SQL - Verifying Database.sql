-- Verify using pgAdmin
-- Select database
SELECT current_database();

-- Display all tables
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public';

-- Check orders
SELECT *
FROM orders
LIMIT 5;

-- Count orders
SELECT COUNT(*)
FROM orders;

-- Check customer and order relationship
SELECT
    c.customer_id,
    c.customer_city,
    o.order_id,
    o.order_status
FROM customers c
JOIN orders o
ON c.customer_id = o.customer_id
LIMIT 10;

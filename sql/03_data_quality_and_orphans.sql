/*
================================================================================
  CommerceLens - Data Quality & Referential Integrity Checks
================================================================================
  Validates row counts and confirms zero orphan records after ETL load.
*/

-- 1. Row counts across all core tables
SELECT 'geolocations' AS table_name, COUNT(*) AS row_count FROM geolocations
UNION ALL SELECT 'customer_list', COUNT(*) FROM customer_list
UNION ALL SELECT 'sellers_list', COUNT(*) FROM sellers_list
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL SELECT 'order_payments', COUNT(*) FROM order_payments
UNION ALL SELECT 'order_reviews', COUNT(*) FROM order_reviews
ORDER BY table_name;

-- 2. Orphan foreign-key checks (every count must be 0)
SELECT 'sellers_without_geo' AS check_name, COUNT(*) AS orphan_count
FROM sellers_list s LEFT JOIN geolocations g ON s.geolocation_id = g.geolocation_id
WHERE g.geolocation_id IS NULL
UNION ALL
SELECT 'customers_without_geo', COUNT(*)
FROM customer_list c LEFT JOIN geolocations g ON c.geolocation_id = g.geolocation_id
WHERE g.geolocation_id IS NULL
UNION ALL
SELECT 'orders_without_customer', COUNT(*)
FROM orders o LEFT JOIN customer_list c ON o.customer_trx_id = c.customer_trx_id
WHERE c.customer_trx_id IS NULL
UNION ALL
SELECT 'items_without_order', COUNT(*)
FROM order_items oi LEFT JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_id IS NULL
UNION ALL
SELECT 'items_without_product', COUNT(*)
FROM order_items oi LEFT JOIN products p ON oi.product_id = p.product_id
WHERE p.product_id IS NULL
UNION ALL
SELECT 'items_without_seller', COUNT(*)
FROM order_items oi LEFT JOIN sellers_list s ON oi.seller_id = s.seller_id
WHERE s.seller_id IS NULL
UNION ALL
SELECT 'payments_without_order', COUNT(*)
FROM order_payments op LEFT JOIN orders o ON op.order_id = o.order_id
WHERE o.order_id IS NULL
UNION ALL
SELECT 'reviews_without_order', COUNT(*)
FROM order_reviews r LEFT JOIN orders o ON r.order_id = o.order_id
WHERE o.order_id IS NULL;

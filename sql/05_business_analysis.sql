/*
================================================================================
  CommerceLens - Business SQL Analysis Suite
================================================================================
  Covers all six core analytical areas using JOINs, GROUP BY, HAVING, CTEs,
  subqueries, and window functions.
*/

-- ============================================================================
-- 1. REVENUE ANALYSIS (Overall KPIs, Order Status & Payment Method Breakdown)
-- ============================================================================
WITH order_revenue AS (
    SELECT
        o.order_id,
        o.order_status,
        o.order_purchase_timestamp,
        COALESCE(SUM(op.payment_value), 0) AS revenue
    FROM orders o
    LEFT JOIN order_payments op ON op.order_id = o.order_id
    GROUP BY o.order_id, o.order_status, o.order_purchase_timestamp
)
SELECT
    order_status,
    COUNT(*) AS order_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS order_share_pct,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(AVG(revenue), 2) AS avg_order_value
FROM order_revenue
GROUP BY order_status
ORDER BY total_revenue DESC;

-- Payment method mix (non-canceled orders)
SELECT
    op.payment_type,
    COUNT(DISTINCT op.order_id) AS orders_count,
    ROUND(SUM(op.payment_value), 2) AS total_payment_value,
    ROUND(SUM(op.payment_value) * 100.0 / SUM(SUM(op.payment_value)) OVER (), 2) AS revenue_share_pct,
    ROUND(AVG(op.payment_installments), 2) AS avg_installments
FROM order_payments op
JOIN orders o ON o.order_id = op.order_id
WHERE o.order_status <> 'canceled'
GROUP BY op.payment_type
ORDER BY total_payment_value DESC;

-- ============================================================================
-- 2. MONTHLY SALES TRENDS (MoM Growth & Running Cumulative Revenue)
-- ============================================================================
WITH monthly_sales AS (
    SELECT
        TO_CHAR(DATE_TRUNC('month', o.order_purchase_timestamp), 'YYYY-MM') AS year_month,
        COUNT(DISTINCT o.order_id) AS total_orders,
        COUNT(DISTINCT cl.subscriber_id) AS unique_customers,
        ROUND(SUM(op.payment_value), 2) AS monthly_revenue
    FROM orders o
    JOIN customer_list cl ON cl.customer_trx_id = o.customer_trx_id
    JOIN order_payments op ON op.order_id = o.order_id
    WHERE o.order_status <> 'canceled'
    GROUP BY 1
)
SELECT
    year_month,
    total_orders,
    unique_customers,
    monthly_revenue,
    ROUND(monthly_revenue / NULLIF(total_orders, 0), 2) AS aov,
    LAG(monthly_revenue) OVER (ORDER BY year_month) AS prev_month_revenue,
    ROUND(
        (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY year_month))
        * 100.0 / NULLIF(LAG(monthly_revenue) OVER (ORDER BY year_month), 0),
        2
    ) AS mom_growth_pct,
    SUM(monthly_revenue) OVER (ORDER BY year_month) AS cumulative_revenue
FROM monthly_sales
ORDER BY year_month;

-- ============================================================================
-- 3. CUSTOMER PURCHASING BEHAVIOR (Frequency, Countries & Age Brackets)
-- ============================================================================
WITH customer_orders AS (
    SELECT
        cl.subscriber_id,
        COUNT(DISTINCT o.order_id) AS order_count,
        COALESCE(SUM(op.payment_value), 0) AS total_spent
    FROM customer_list cl
    JOIN orders o ON o.customer_trx_id = cl.customer_trx_id
    LEFT JOIN order_payments op ON op.order_id = o.order_id
    WHERE o.order_status <> 'canceled'
    GROUP BY cl.subscriber_id
)
SELECT
    CASE WHEN order_count = 1 THEN 'One-Time Buyer (1)'
         WHEN order_count = 2 THEN 'Repeat Buyer (2)'
         ELSE 'Frequent Buyer (3+)' END AS buyer_type,
    COUNT(*) AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS customer_share_pct,
    ROUND(SUM(total_spent), 2) AS total_revenue,
    ROUND(AVG(total_spent), 2) AS avg_ltv
FROM customer_orders
GROUP BY 1
ORDER BY customer_count DESC;

-- Top 10 customer countries by revenue
SELECT
    g.geo_country AS customer_country,
    COUNT(DISTINCT cl.subscriber_id) AS unique_customers,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(op.payment_value), 2) AS total_revenue,
    ROUND(SUM(op.payment_value) * 100.0 / SUM(SUM(op.payment_value)) OVER (), 2) AS revenue_share_pct
FROM orders o
JOIN customer_list cl ON cl.customer_trx_id = o.customer_trx_id
JOIN geolocations g ON g.geolocation_id = cl.geolocation_id
JOIN order_payments op ON op.order_id = o.order_id
WHERE o.order_status <> 'canceled'
GROUP BY g.geo_country
ORDER BY total_revenue DESC
LIMIT 10;

-- Customer age bracket performance
SELECT
    CASE
        WHEN cl.age < 25 THEN '18-24'
        WHEN cl.age BETWEEN 25 AND 34 THEN '25-34'
        WHEN cl.age BETWEEN 35 AND 44 THEN '35-44'
        WHEN cl.age BETWEEN 45 AND 54 THEN '45-54'
        ELSE '55+'
    END AS age_group,
    COUNT(DISTINCT cl.subscriber_id) AS unique_customers,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(op.payment_value), 2) AS total_revenue,
    ROUND(AVG(op.payment_value), 2) AS avg_payment
FROM orders o
JOIN customer_list cl ON cl.customer_trx_id = o.customer_trx_id
JOIN order_payments op ON op.order_id = o.order_id
WHERE o.order_status <> 'canceled'
GROUP BY 1
ORDER BY 1;

-- ============================================================================
-- 4. PRODUCT CATEGORY PERFORMANCE (Revenue, Share, Median Price & Rating)
-- ============================================================================
WITH order_latest_review AS (
    SELECT DISTINCT ON (order_id) order_id, review_score
    FROM order_reviews
    ORDER BY order_id, review_creation_date DESC NULLS LAST
)
SELECT
    p.product_category_name,
    COUNT(*) AS units_sold,
    COUNT(DISTINCT oi.order_id) AS orders_count,
    ROUND(SUM(oi.price), 2) AS item_revenue,
    ROUND(SUM(oi.price) * 100.0 / SUM(SUM(oi.price)) OVER (), 2) AS revenue_share_pct,
    ROUND(AVG(oi.price), 2) AS avg_item_price,
    ROUND(AVG(olr.review_score), 2) AS avg_review_score
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN order_latest_review olr ON olr.order_id = oi.order_id
WHERE o.order_status <> 'canceled'
GROUP BY p.product_category_name
HAVING COUNT(*) >= 100
ORDER BY item_revenue DESC
LIMIT 15;

-- ============================================================================
-- 5. SELLER PERFORMANCE (Top Ranked Sellers & Late Shipment Accountability)
-- ============================================================================
WITH seller_metrics AS (
    SELECT
        s.seller_id,
        s.seller_name,
        g.geo_country AS seller_country,
        COUNT(DISTINCT oi.order_id) AS total_orders,
        COUNT(*) AS units_sold,
        ROUND(SUM(oi.price), 2) AS item_revenue,
        ROUND(
            SUM(CASE WHEN o.order_delivered_carrier_date > oi.shipping_limit_date THEN 1 ELSE 0 END)
            * 100.0 / NULLIF(COUNT(*), 0),
            2
        ) AS late_shipment_pct
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    JOIN sellers_list s ON s.seller_id = oi.seller_id
    JOIN geolocations g ON g.geolocation_id = s.geolocation_id
    WHERE o.order_status <> 'canceled'
    GROUP BY s.seller_id, s.seller_name, g.geo_country
    HAVING COUNT(DISTINCT oi.order_id) >= 50
)
SELECT
    DENSE_RANK() OVER (ORDER BY item_revenue DESC) AS revenue_rank,
    seller_id,
    seller_name,
    seller_country,
    total_orders,
    units_sold,
    item_revenue,
    late_shipment_pct
FROM seller_metrics
ORDER BY revenue_rank
LIMIT 15;

-- ============================================================================
-- 6. DELIVERY PERFORMANCE (On-Time vs Late, Cross-Border Routes & Reviews)
-- ============================================================================
WITH delivered_orders AS (
    SELECT
        o.order_id,
        (o.order_delivered_customer_date::date - o.order_purchase_timestamp::date) AS delivery_days,
        CASE
            WHEN o.order_delivered_customer_date::date > o.order_estimated_delivery_date THEN 'late_delivery'
            ELSE 'on_time'
        END AS delivery_status
    FROM orders o
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
),
latest_review AS (
    SELECT DISTINCT ON (order_id) order_id, review_score
    FROM order_reviews
    ORDER BY order_id, review_creation_date DESC NULLS LAST
)
SELECT
    d.delivery_status,
    COUNT(*) AS order_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS share_pct,
    ROUND(AVG(d.delivery_days), 2) AS avg_delivery_days,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY d.delivery_days) AS median_delivery_days,
    ROUND(AVG(lr.review_score), 2) AS avg_review_score
FROM delivered_orders d
LEFT JOIN latest_review lr ON lr.order_id = d.order_id
GROUP BY d.delivery_status
ORDER BY order_count DESC;

-- Top Cross-Border & Domestic Delivery Routes (minimum 100 orders)
SELECT
    seller_country,
    customer_country,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(
        SUM(CASE WHEN delivery_status = 'late_delivery' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS late_delivery_pct,
    ROUND(AVG(delivery_days), 2) AS avg_delivery_days
FROM (
    SELECT DISTINCT
        order_id,
        seller_country,
        customer_country,
        delivery_status,
        delivery_days
    FROM vw_delivery_items
    WHERE order_status = 'delivered'
      AND delivery_days IS NOT NULL
) route_orders
GROUP BY seller_country, customer_country
HAVING COUNT(DISTINCT order_id) >= 100
ORDER BY total_orders DESC
LIMIT 15;

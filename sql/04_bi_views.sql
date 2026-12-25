/*
================================================================================
  CommerceLens - Power BI Analytical Views
================================================================================
  Provides clean, general-purpose dimensional and fact views for Power BI
  without hardcoded date-range filters so interactive slicers work across
  all available years (2022-2024).
*/

-- 1. Calendar dimension (2022-01-01 to 2024-12-31)
CREATE OR REPLACE VIEW calendar AS
SELECT
    d::date AS date,
    DATE_TRUNC('month', d)::date AS month_start,
    DATE_TRUNC('year', d)::date AS year_start,
    EXTRACT(YEAR FROM d)::int AS year,
    EXTRACT(QUARTER FROM d)::int AS quarter,
    'Q' || EXTRACT(QUARTER FROM d)::int AS quarter_label,
    EXTRACT(MONTH FROM d)::int AS month_number,
    TRIM(TO_CHAR(d, 'Month')) AS month_name,
    TO_CHAR(d, 'Mon') AS month_short,
    EXTRACT(DAY FROM d)::int AS day_of_month,
    EXTRACT(ISODOW FROM d)::int AS day_of_week_iso,
    TRIM(TO_CHAR(d, 'Day')) AS day_name,
    EXTRACT(ISODOW FROM d) IN (6, 7) AS is_weekend,
    TO_CHAR(d, 'YYYY-MM') AS year_month,
    TO_CHAR(d, 'Mon YYYY') AS month_year_label
FROM generate_series('2022-01-01'::date, '2024-12-31'::date, '1 day'::interval) AS d
ORDER BY date;

-- 2. Item-level fact view (Products, Sellers, Routes, Delivery)
CREATE OR REPLACE VIEW vw_delivery_items AS
WITH last_review AS (
    SELECT order_id, review_score
    FROM (
        SELECT
            order_id,
            review_score,
            ROW_NUMBER() OVER (
                PARTITION BY order_id
                ORDER BY review_creation_date DESC NULLS LAST, review_answer_timestamp DESC NULLS LAST
            ) AS rn
        FROM order_reviews
    ) ranked
    WHERE rn = 1
)
SELECT
    oi.order_id,
    oi.order_item_id,
    oi.product_id,
    pr.product_category_name,
    oi.seller_id,
    sl.seller_name,
    g_s.geo_country AS seller_country,
    g_s.geolocation_city AS seller_city,
    cl.customer_trx_id,
    cl.subscriber_id,
    g_c.geolocation_id AS customer_geo_id,
    g_c.geo_country AS customer_country,
    g_c.geolocation_city AS customer_city,
    o.order_status,
    o.order_purchase_timestamp::date AS order_date,
    oi.price AS item_price,
    oi.freight_value,
    (oi.price + oi.freight_value) AS line_total,
    CASE
        WHEN o.order_status = 'canceled' THEN 'canceled'
        WHEN o.order_delivered_customer_date IS NULL THEN 'pending'
        WHEN o.order_delivered_customer_date::date > o.order_estimated_delivery_date THEN 'late_delivery'
        ELSE 'on_time'
    END AS delivery_status,
    CASE
        WHEN o.order_delivered_customer_date IS NOT NULL
            THEN (o.order_delivered_customer_date::date - o.order_purchase_timestamp::date)::int
        ELSE NULL
    END AS delivery_days,
    CASE
        WHEN o.order_status = 'canceled' AND o.order_delivered_carrier_date IS NULL THEN 'canceled_before_shipping'
        WHEN o.order_delivered_carrier_date IS NULL OR oi.shipping_limit_date IS NULL THEN 'pending'
        WHEN o.order_delivered_carrier_date > oi.shipping_limit_date THEN 'late_seller'
        ELSE 'on_time_seller'
    END AS seller_delivery_status,
    lr.review_score
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN customer_list cl ON cl.customer_trx_id = o.customer_trx_id
JOIN sellers_list sl ON sl.seller_id = oi.seller_id
JOIN products pr ON pr.product_id = oi.product_id
JOIN geolocations g_c ON g_c.geolocation_id = cl.geolocation_id
JOIN geolocations g_s ON g_s.geolocation_id = sl.geolocation_id
LEFT JOIN last_review lr ON lr.order_id = o.order_id;

-- 3. Order-level fact view (Sales, Revenue, Delivery Summary)
CREATE OR REPLACE VIEW vw_order_facts AS
WITH pay_agg AS (
    SELECT
        order_id,
        SUM(payment_value) AS order_revenue,
        MAX(CASE WHEN payment_sequential = 1 THEN payment_type END) AS primary_payment_type,
        MAX(payment_installments) AS max_installments
    FROM order_payments
    GROUP BY order_id
),
item_agg AS (
    SELECT
        order_id,
        COUNT(*) AS item_count,
        SUM(price) AS item_subtotal,
        SUM(freight_value) AS freight_total
    FROM order_items
    GROUP BY order_id
),
last_review AS (
    SELECT order_id, review_score
    FROM (
        SELECT
            order_id,
            review_score,
            ROW_NUMBER() OVER (
                PARTITION BY order_id
                ORDER BY review_creation_date DESC NULLS LAST, review_answer_timestamp DESC NULLS LAST
            ) AS rn
        FROM order_reviews
    ) ranked
    WHERE rn = 1
)
SELECT
    o.order_id,
    cl.subscriber_id,
    cl.customer_trx_id,
    cl.age AS customer_age,
    cl.gender AS customer_gender,
    g_c.geolocation_id AS customer_geo_id,
    g_c.geo_country AS customer_country,
    g_c.geolocation_city AS customer_city,
    o.order_status,
    o.order_purchase_timestamp::date AS order_date,
    COALESCE(p.order_revenue, 0)::numeric(12, 2) AS order_revenue,
    COALESCE(i.item_subtotal, 0)::numeric(12, 2) AS item_subtotal,
    COALESCE(i.freight_total, 0)::numeric(12, 2) AS freight_total,
    COALESCE(i.item_count, 0)::int AS item_count,
    COALESCE(p.primary_payment_type, 'unknown') AS primary_payment_type,
    COALESCE(p.max_installments, 0)::int AS max_installments,
    lr.review_score,
    CASE
        WHEN o.order_status = 'canceled' THEN 'canceled'
        WHEN o.order_delivered_customer_date IS NULL THEN 'pending'
        WHEN o.order_delivered_customer_date::date > o.order_estimated_delivery_date THEN 'late_delivery'
        ELSE 'on_time'
    END AS delivery_status,
    CASE
        WHEN o.order_delivered_customer_date IS NOT NULL
            THEN (o.order_delivered_customer_date::date - o.order_purchase_timestamp::date)::int
        ELSE NULL
    END AS delivery_days,
    CASE
        WHEN o.order_delivered_customer_date IS NOT NULL
            THEN (o.order_estimated_delivery_date - o.order_delivered_customer_date::date)::int
        ELSE NULL
    END AS days_ahead_of_estimate
FROM orders o
JOIN customer_list cl ON cl.customer_trx_id = o.customer_trx_id
JOIN geolocations g_c ON g_c.geolocation_id = cl.geolocation_id
LEFT JOIN pay_agg p ON p.order_id = o.order_id
LEFT JOIN item_agg i ON i.order_id = o.order_id
LEFT JOIN last_review lr ON lr.order_id = o.order_id;

-- 4. Customer cohort retention view
CREATE OR REPLACE VIEW vw_customer_cohorts AS
WITH cohort_orders AS (
    SELECT
        DATE_TRUNC('month', cl.first_order_date)::date AS cohort_month,
        (
            (EXTRACT(YEAR FROM o.order_purchase_timestamp)::int * 12 + EXTRACT(MONTH FROM o.order_purchase_timestamp)::int)
            - (EXTRACT(YEAR FROM cl.first_order_date)::int * 12 + EXTRACT(MONTH FROM cl.first_order_date)::int)
        ) AS month_number,
        COUNT(DISTINCT cl.subscriber_id) AS active_users
    FROM orders o
    JOIN customer_list cl ON cl.customer_trx_id = o.customer_trx_id
    WHERE o.order_status <> 'canceled'
      AND cl.first_order_date IS NOT NULL
    GROUP BY 1, 2
    HAVING (
        (EXTRACT(YEAR FROM o.order_purchase_timestamp)::int * 12 + EXTRACT(MONTH FROM o.order_purchase_timestamp)::int)
        - (EXTRACT(YEAR FROM cl.first_order_date)::int * 12 + EXTRACT(MONTH FROM cl.first_order_date)::int)
    ) >= 0
)
SELECT
    cohort_month,
    month_number,
    active_users,
    ROUND(
        active_users::numeric / FIRST_VALUE(active_users) OVER (PARTITION BY cohort_month ORDER BY month_number) * 100,
        2
    ) AS retention_pct
FROM cohort_orders
ORDER BY cohort_month, month_number;

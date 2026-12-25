/*
================================================================================
  CommerceLens - Database Schema Setup (DDL)
================================================================================
  Creates the normalized PostgreSQL schema for CommerceLens e-commerce analytics.
  Includes 8 core transactional/reference tables plus customer_segments for RFM.
*/

DROP VIEW IF EXISTS vw_seller_performance CASCADE;
DROP VIEW IF EXISTS vw_customer_cohorts CASCADE;
DROP VIEW IF EXISTS vw_delivery_items CASCADE;
DROP VIEW IF EXISTS vw_order_facts CASCADE;
DROP VIEW IF EXISTS calendar CASCADE;

DROP TABLE IF EXISTS customer_segments CASCADE;
DROP TABLE IF EXISTS order_reviews CASCADE;
DROP TABLE IF EXISTS order_payments CASCADE;
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS sellers_list CASCADE;
DROP TABLE IF EXISTS customer_list CASCADE;
DROP TABLE IF EXISTS geolocations CASCADE;
DROP TYPE IF EXISTS order_status_type CASCADE;

CREATE TYPE order_status_type AS ENUM (
    'created',
    'approved',
    'invoiced',
    'processing',
    'shipped',
    'delivered',
    'canceled',
    'unavailable'
);

CREATE TABLE geolocations (
    geo_postal_code VARCHAR(16) NOT NULL,
    geo_lat DOUBLE PRECISION,
    geo_lon DOUBLE PRECISION,
    geolocation_city VARCHAR(128) NOT NULL,
    geo_country VARCHAR(64) NOT NULL,
    PRIMARY KEY (geo_postal_code, geolocation_city)
);

CREATE TABLE customer_list (
    customer_trx_id VARCHAR(32) PRIMARY KEY,
    subscriber_id VARCHAR(32) NOT NULL,
    subscribe_date DATE NOT NULL,
    first_order_date DATE,
    customer_postal_code VARCHAR(16) NOT NULL,
    customer_city VARCHAR(128) NOT NULL,
    customer_country VARCHAR(64) NOT NULL,
    customer_country_code CHAR(2),
    age SMALLINT CHECK (age >= 13 AND age <= 150),
    gender VARCHAR(50),
    CONSTRAINT fk_customer_geo_postal
        FOREIGN KEY (customer_postal_code, customer_city)
        REFERENCES geolocations (geo_postal_code, geolocation_city)
);
CREATE INDEX idx_customer_subscriber ON customer_list (subscriber_id);

CREATE TABLE sellers_list (
    seller_id VARCHAR(32) PRIMARY KEY,
    seller_name VARCHAR(255) NOT NULL,
    seller_postal_code VARCHAR(16) NOT NULL,
    seller_city VARCHAR(128) NOT NULL,
    country_code CHAR(2),
    seller_country VARCHAR(64) NOT NULL,
    CONSTRAINT fk_seller_geo_postal
        FOREIGN KEY (seller_postal_code, seller_city)
        REFERENCES geolocations (geo_postal_code, geolocation_city)
);

CREATE TABLE products (
    product_id VARCHAR(32) PRIMARY KEY,
    product_category_name VARCHAR(64) NOT NULL DEFAULT 'Unknown',
    product_weight_gr INTEGER CHECK (product_weight_gr >= 0),
    product_length_cm INTEGER CHECK (product_length_cm >= 0),
    product_height_cm INTEGER CHECK (product_height_cm >= 0),
    product_width_cm INTEGER CHECK (product_width_cm >= 0)
);
CREATE INDEX idx_products_category ON products (product_category_name);

CREATE TABLE orders (
    order_id VARCHAR(32) PRIMARY KEY,
    customer_trx_id VARCHAR(32) UNIQUE NOT NULL REFERENCES customer_list (customer_trx_id),
    order_status order_status_type NOT NULL,
    order_purchase_timestamp TIMESTAMP NOT NULL,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date DATE NOT NULL
);
CREATE INDEX idx_orders_customer_trx ON orders (customer_trx_id);
CREATE INDEX idx_orders_purchase_ts ON orders (order_purchase_timestamp);
CREATE INDEX idx_orders_status ON orders (order_status);

CREATE TABLE order_items (
    order_id VARCHAR(32) NOT NULL REFERENCES orders (order_id),
    order_item_id SMALLINT NOT NULL CHECK (order_item_id > 0),
    product_id VARCHAR(32) NOT NULL REFERENCES products (product_id),
    seller_id VARCHAR(32) NOT NULL REFERENCES sellers_list (seller_id),
    shipping_limit_date TIMESTAMP,
    price NUMERIC(12, 2) NOT NULL CHECK (price >= 0),
    freight_value NUMERIC(12, 2) NOT NULL CHECK (freight_value >= 0),
    PRIMARY KEY (order_id, order_item_id)
);
CREATE INDEX idx_order_items_product ON order_items (product_id);
CREATE INDEX idx_order_items_seller ON order_items (seller_id);

CREATE TABLE order_payments (
    order_id VARCHAR(32) NOT NULL REFERENCES orders (order_id),
    payment_sequential SMALLINT NOT NULL CHECK (payment_sequential > 0),
    payment_type VARCHAR(32) NOT NULL,
    payment_installments SMALLINT NOT NULL CHECK (payment_installments >= 0),
    payment_value NUMERIC(12, 2) NOT NULL CHECK (payment_value >= 0),
    PRIMARY KEY (order_id, payment_sequential)
);

CREATE TABLE order_reviews (
    review_id VARCHAR(32) NOT NULL,
    order_id VARCHAR(32) NOT NULL REFERENCES orders (order_id),
    review_score SMALLINT NOT NULL CHECK (review_score BETWEEN 1 AND 5),
    review_comment_title_en VARCHAR(200),
    review_comment_message_en VARCHAR(3000),
    review_creation_date DATE,
    review_answer_timestamp TIMESTAMP
);
CREATE INDEX idx_order_reviews_order ON order_reviews (order_id);

CREATE TABLE customer_segments (
    subscriber_id VARCHAR(32) PRIMARY KEY,
    customer_segment VARCHAR(64) NOT NULL,
    recency_days INTEGER NOT NULL CHECK (recency_days >= 0),
    frequency INTEGER NOT NULL CHECK (frequency >= 1),
    monetary NUMERIC(12, 2) NOT NULL CHECK (monetary >= 0),
    cluster_label VARCHAR(16) NOT NULL
);

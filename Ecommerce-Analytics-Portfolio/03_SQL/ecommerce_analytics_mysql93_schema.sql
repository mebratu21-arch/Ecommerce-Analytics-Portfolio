-- ============================================================================
-- GlobalShop Online — MySQL 9.3 Database Schema & Data Integrity Layer
-- Database : ecommerce_analytics
-- File     : 03_SQL/ecommerce_analytics_mysql93_schema.sql
-- Dataset  : 100% SYNTHETIC (GlobalShop Online, FY2024–FY2025, USD)
-- Engine   : InnoDB | Charset: utf8mb4 | Collation: utf8mb4_0900_ai_ci
-- ============================================================================

CREATE DATABASE IF NOT EXISTS ecommerce_analytics
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;

USE ecommerce_analytics;

-- Drop in reverse foreign-key order for clean idempotent rebuilds
DROP VIEW  IF EXISTS vw_net_sales_order_items;
DROP VIEW  IF EXISTS vw_active_sales_orders;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS countries;

-- ============================================================================
-- 1. COUNTRIES (Geographic & Tax Dimension — 25 rows)
-- ============================================================================
CREATE TABLE countries (
    country_code                CHAR(2)         NOT NULL COMMENT 'ISO 3166-1 alpha-2 PK',
    country_name                VARCHAR(60)     NOT NULL,
    region                      VARCHAR(30)     NOT NULL,
    sub_region                  VARCHAR(40)     NOT NULL,
    currency_code               CHAR(3)         NOT NULL COMMENT 'ISO 4217 local currency',
    vat_tax_rate                DECIMAL(5,3)    NOT NULL,
    shipping_zone               VARCHAR(10)     NOT NULL,
    base_shipping_fee_usd       DECIMAL(8,2)    NOT NULL,
    avg_delivery_days           SMALLINT UNSIGNED NOT NULL,
    primary_warehouse           VARCHAR(10)     NOT NULL,
    market_tier                 VARCHAR(10)     NOT NULL,
    free_shipping_threshold_usd DECIMAL(8,2)    NOT NULL,
    is_eu_member                ENUM('Yes','No') NOT NULL,
    PRIMARY KEY (country_code),
    KEY idx_countries_region (region),
    CONSTRAINT chk_countries_vat CHECK (vat_tax_rate BETWEEN 0.000 AND 0.500),
    CONSTRAINT chk_countries_ship_fee CHECK (base_shipping_fee_usd >= 0.00)
) ENGINE=InnoDB COMMENT='Global market reference dimension';

-- ============================================================================
-- 2. CUSTOMERS (Customer Dimension — 5,000 rows)
-- Note: email, phone, date_of_birth, postal_code allow honest NULLs for
--       unrecoverable PII from data cleaning.
-- ============================================================================
CREATE TABLE customers (
    customer_id                 VARCHAR(12)     NOT NULL COMMENT 'Business key CUST-00001..',
    first_name                  VARCHAR(50)     NOT NULL,
    last_name                   VARCHAR(50)     NOT NULL,
    full_name                   VARCHAR(100)    NOT NULL,
    email                       VARCHAR(120)    NULL     COMMENT 'RFC 2606 synthetic email; nullable',
    phone                       VARCHAR(30)     NULL     COMMENT 'Synthetic 555 number; nullable',
    gender                      VARCHAR(25)     NOT NULL,
    date_of_birth               DATE            NULL,
    age_group                   VARCHAR(10)     NOT NULL,
    country_code                CHAR(2)         NOT NULL,
    city                        VARCHAR(60)     NOT NULL,
    postal_code                 VARCHAR(20)     NULL,
    signup_date                 DATE            NOT NULL,
    acquisition_channel         VARCHAR(30)     NOT NULL,
    customer_segment            VARCHAR(20)     NOT NULL,
    loyalty_tier                VARCHAR(15)     NOT NULL,
    marketing_opt_in            ENUM('Yes','No') NOT NULL,
    is_active                   ENUM('Yes','No') NOT NULL,
    PRIMARY KEY (customer_id),
    UNIQUE KEY uq_customers_email (email),
    KEY idx_customers_country (country_code),
    KEY idx_customers_signup (signup_date),
    KEY idx_customers_segment_tier (customer_segment, loyalty_tier),
    CONSTRAINT fk_customers_country
        FOREIGN KEY (country_code) REFERENCES countries(country_code)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB COMMENT='Synthetic customer master table';

-- ============================================================================
-- 3. PRODUCTS (Product Catalog Dimension — 500 SKUs)
-- ============================================================================
CREATE TABLE products (
    product_id                  VARCHAR(12)     NOT NULL COMMENT 'Business key PROD-0001..',
    sku                         VARCHAR(25)     NOT NULL,
    product_name                VARCHAR(120)    NOT NULL,
    category                    VARCHAR(40)     NOT NULL,
    sub_category                VARCHAR(40)     NOT NULL,
    brand                       VARCHAR(40)     NOT NULL,
    unit_cost_usd               DECIMAL(10,2)   NOT NULL,
    unit_price_usd              DECIMAL(10,2)   NOT NULL,
    gross_margin_pct            DECIMAL(5,2)    NOT NULL,
    weight_kg                   DECIMAL(6,2)    NOT NULL,
    rating_avg                  DECIMAL(3,1)    NOT NULL,
    review_count                INT UNSIGNED    NOT NULL,
    launch_date                 DATE            NOT NULL,
    is_discontinued             ENUM('Yes','No') NOT NULL,
    supplier_name               VARCHAR(80)     NOT NULL,
    PRIMARY KEY (product_id),
    UNIQUE KEY uq_products_sku (sku),
    KEY idx_products_category_sub (category, sub_category),
    KEY idx_products_brand (brand),
    CONSTRAINT chk_products_price CHECK (unit_price_usd > 0.00),
    CONSTRAINT chk_products_cost CHECK (unit_cost_usd >= 0.00 AND unit_cost_usd <= unit_price_usd),
    CONSTRAINT chk_products_rating CHECK (rating_avg BETWEEN 1.0 AND 5.0)
) ENGINE=InnoDB COMMENT='Synthetic product catalog';

-- ============================================================================
-- 4. ORDERS (Order Header Fact Table — 20,000 rows)
-- IMPORTANT: order_id is an INVOICE/ORDER key, NOT a unique customer!
--            Always filter order_status when measuring completed sales.
-- ============================================================================
CREATE TABLE orders (
    order_id                    VARCHAR(12)     NOT NULL COMMENT 'Invoice/Order ID ORD-000001..',
    customer_id                 VARCHAR(12)     NOT NULL,
    order_date                  DATE            NOT NULL,
    order_timestamp             DATETIME        NOT NULL,
    ship_date                   DATE            NULL,
    delivery_date               DATE            NULL,
    country_code                CHAR(2)         NOT NULL,
    shipping_city               VARCHAR(60)     NOT NULL,
    sales_channel               VARCHAR(25)     NOT NULL,
    campaign_id                 VARCHAR(12)     NULL,
    promo_code                  VARCHAR(20)     NULL,
    order_status                VARCHAR(25)     NOT NULL,
    cancellation_reason         VARCHAR(40)     NULL,
    item_count                  INT UNSIGNED    NOT NULL,
    gross_subtotal_usd          DECIMAL(12,2)   NOT NULL,
    discount_amount_usd         DECIMAL(12,2)   NOT NULL,
    net_subtotal_usd            DECIMAL(12,2)   NOT NULL,
    shipping_fee_usd            DECIMAL(8,2)    NOT NULL,
    tax_amount_usd              DECIMAL(10,2)   NOT NULL,
    order_total_usd             DECIMAL(12,2)   NOT NULL,
    cogs_total_usd              DECIMAL(12,2)   NOT NULL,
    gross_profit_usd            DECIMAL(12,2)   NOT NULL,
    warehouse_code              VARCHAR(10)     NOT NULL,
    PRIMARY KEY (order_id),
    KEY idx_orders_status_date (order_status, order_date),
    KEY idx_orders_customer_date (customer_id, order_date),
    KEY idx_orders_country_date (country_code, order_date),
    KEY idx_orders_date (order_date),
    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_orders_country
        FOREIGN KEY (country_code) REFERENCES countries(country_code)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_orders_status CHECK (
        order_status IN ('Delivered','Shipped','Processing','Cancelled','Returned','Partially Returned')
    ),
    CONSTRAINT chk_orders_amounts CHECK (
        item_count > 0 AND gross_subtotal_usd >= 0.00 AND discount_amount_usd >= 0.00
    )
) ENGINE=InnoDB COMMENT='Order header fact table (includes Cancelled & Returned statuses)';

-- ============================================================================
-- 5. ORDER_ITEMS (Order Line-Item Fact Table — 50,684 rows)
-- IMPORTANT: Grain = 1 row per (order_id, product_id). Joining orders ->
--            order_items creates 1:N fan-out; never SUM orders.net_subtotal_usd
--            after that join! Use line_total_usd for item/category revenue.
-- ============================================================================
CREATE TABLE order_items (
    order_item_id               VARCHAR(12)     NOT NULL COMMENT 'Line-item PK OI-0000001..',
    order_id                    VARCHAR(12)     NOT NULL,
    product_id                  VARCHAR(12)     NOT NULL,
    quantity                    INT UNSIGNED    NOT NULL,
    unit_price_usd              DECIMAL(10,2)   NOT NULL,
    unit_cost_usd               DECIMAL(10,2)   NOT NULL,
    discount_pct                DECIMAL(4,2)    NOT NULL,
    gross_line_amount_usd       DECIMAL(12,2)   NOT NULL,
    discount_amount_usd         DECIMAL(12,2)   NOT NULL,
    line_total_usd              DECIMAL(12,2)   NOT NULL,
    line_cost_usd               DECIMAL(12,2)   NOT NULL,
    line_profit_usd             DECIMAL(12,2)   NOT NULL,
    is_returned                 ENUM('Yes','No') NOT NULL,
    PRIMARY KEY (order_item_id),
    KEY idx_oi_order_returned (order_id, is_returned),
    KEY idx_oi_product_returned (product_id, is_returned),
    CONSTRAINT fk_oi_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_oi_product
        FOREIGN KEY (product_id) REFERENCES products(product_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_oi_qty CHECK (quantity > 0),
    CONSTRAINT chk_oi_disc CHECK (discount_pct BETWEEN 0.00 AND 1.00)
) ENGINE=InnoDB COMMENT='Order line-item fact table with return indicator';

-- ============================================================================
-- SEMANTIC BI VIEWS (Enforce Revenue Integrity Across All Analysts)
-- ============================================================================

-- View 1: Non-cancelled orders (excludes Cancelled rows before aggregation)
CREATE OR REPLACE VIEW vw_active_sales_orders AS
SELECT *
FROM orders
WHERE order_status <> 'Cancelled';

-- View 2: Net kept line items (excludes Cancelled orders AND Returned items!)
CREATE OR REPLACE VIEW vw_net_sales_order_items AS
SELECT
    oi.order_item_id,
    oi.order_id,
    o.customer_id,
    o.order_date,
    o.country_code,
    o.order_status,
    oi.product_id,
    oi.quantity,
    oi.gross_line_amount_usd,
    oi.discount_amount_usd,
    oi.line_total_usd,
    oi.line_cost_usd,
    oi.line_profit_usd,
    oi.is_returned
FROM order_items oi
INNER JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.order_status <> 'Cancelled'
  AND oi.is_returned = 'No';

-- ============================================================================
-- MYSQL 9.3 BULK LOAD TEMPLATE (Run from client with --local-infile=1)
-- Adjust path to: Ecommerce-Analytics-Portfolio/01_Dataset/cleaned/
-- ============================================================================
/*
SET GLOBAL local_infile = 1;

LOAD DATA LOCAL INFILE '01_Dataset/cleaned/countries.csv'
INTO TABLE countries
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE '01_Dataset/cleaned/customers.csv'
INTO TABLE customers
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS
(customer_id, first_name, last_name, full_name, @email, @phone, gender, @dob,
 age_group, country_code, city, @postal, signup_date, acquisition_channel,
 customer_segment, loyalty_tier, marketing_opt_in, is_active)
SET email         = NULLIF(@email, ''),
    phone         = NULLIF(@phone, ''),
    date_of_birth = NULLIF(@dob, ''),
    postal_code   = NULLIF(@postal, '');

LOAD DATA LOCAL INFILE '01_Dataset/cleaned/products.csv'
INTO TABLE products
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE '01_Dataset/cleaned/orders.csv'
INTO TABLE orders
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS
(order_id, customer_id, order_date, order_timestamp, @ship_date, @delivery_date,
 country_code, shipping_city, sales_channel, @campaign_id, @promo_code,
 order_status, @cancel_reason, item_count, gross_subtotal_usd,
 discount_amount_usd, net_subtotal_usd, shipping_fee_usd, tax_amount_usd,
 order_total_usd, cogs_total_usd, gross_profit_usd, warehouse_code)
SET ship_date           = NULLIF(@ship_date, ''),
    delivery_date       = NULLIF(@delivery_date, ''),
    campaign_id         = NULLIF(@campaign_id, ''),
    promo_code          = NULLIF(@promo_code, ''),
    cancellation_reason = NULLIF(@cancel_reason, '');

LOAD DATA LOCAL INFILE '01_Dataset/cleaned/order_items.csv'
INTO TABLE order_items
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;
*/

-- Post-load data quality audit (verify 0 mismatches)
SELECT 'countries'   AS tbl, COUNT(*) AS row_cnt FROM countries
UNION ALL SELECT 'customers',   COUNT(*) FROM customers
UNION ALL SELECT 'products',    COUNT(*) FROM products
UNION ALL SELECT 'orders',      COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items;

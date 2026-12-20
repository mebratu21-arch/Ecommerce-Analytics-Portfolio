-- ============================================================================
-- GlobalShop Online — SQL Data Cleaning Pipeline (Raw Staging -> Clean)
-- File: 03_SQL/data_cleaning.sql
-- Dialect: MySQL 8.0+ (uses CTEs & ROW_NUMBER window functions)
-- DISCLAIMER: 100% SYNTHETIC DATASET.
-- ============================================================================

USE globalshop_online;

-- Assumes raw tables are loaded into stg_customers, stg_products, stg_orders,
-- stg_order_items, stg_payments, stg_returns, stg_marketing, stg_inventory.

-- 1. Audit duplicate counts in raw staging tables
SELECT 'customers'   AS table_name, COUNT(*) AS raw_rows, COUNT(DISTINCT customer_id)   AS unique_pks FROM stg_customers
UNION ALL
SELECT 'products',    COUNT(*), COUNT(DISTINCT product_id)    FROM stg_products
UNION ALL
SELECT 'orders',      COUNT(*), COUNT(DISTINCT order_id)      FROM stg_orders
UNION ALL
SELECT 'order_items', COUNT(*), COUNT(DISTINCT order_item_id) FROM stg_order_items
UNION ALL
SELECT 'payments',    COUNT(*), COUNT(DISTINCT payment_id)    FROM stg_payments
UNION ALL
SELECT 'returns',     COUNT(*), COUNT(DISTINCT return_id)     FROM stg_returns
UNION ALL
SELECT 'marketing',   COUNT(*), COUNT(DISTINCT campaign_id)   FROM stg_marketing
UNION ALL
SELECT 'inventory',   COUNT(*), COUNT(DISTINCT inventory_id)  FROM stg_inventory;

-- 2. Deduplicate & standardize Customers
CREATE OR REPLACE VIEW vw_clean_customers AS
WITH deduped AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY signup_date ASC) AS rn
    FROM stg_customers
)
SELECT
    customer_id,
    TRIM(first_name) AS first_name,
    TRIM(last_name)  AS last_name,
    TRIM(full_name)  AS full_name,
    NULLIF(LOWER(TRIM(email)), '') AS email,
    CASE
        WHEN UPPER(TRIM(COALESCE(phone, ''))) IN ('', 'N/A', 'NA', 'NONE') THEN NULL
        ELSE TRIM(phone)
    END AS phone,
    CASE
        WHEN LOWER(TRIM(COALESCE(gender, ''))) IN ('', 'unknown', 'n/a') THEN 'Prefer not to say'
        ELSE TRIM(gender)
    END AS gender,
    NULLIF(date_of_birth, '') AS date_of_birth,
    age_group,
    UPPER(TRIM(country_code)) AS country_code,
    TRIM(city) AS city,
    NULLIF(TRIM(postal_code), '') AS postal_code,
    signup_date,
    acquisition_channel,
    customer_segment,
    loyalty_tier,
    marketing_opt_in,
    is_active
FROM deduped
WHERE rn = 1;

-- 3. Deduplicate & standardize Order_Items (recompute blank line_total_usd)
CREATE OR REPLACE VIEW vw_clean_order_items AS
WITH deduped AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY order_item_id ORDER BY order_id) AS rn
    FROM stg_order_items
)
SELECT
    order_item_id,
    order_id,
    product_id,
    quantity,
    unit_price_usd,
    unit_cost_usd,
    discount_pct,
    gross_line_amount_usd,
    discount_amount_usd,
    COALESCE(line_total_usd, ROUND(gross_line_amount_usd - discount_amount_usd, 2)) AS line_total_usd,
    line_cost_usd,
    line_profit_usd,
    is_returned
FROM deduped
WHERE rn = 1;

-- 4. Deduplicate & standardize Orders (fix casing/whitespace + recompute order_total_usd)
CREATE OR REPLACE VIEW vw_clean_orders AS
WITH deduped AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_timestamp ASC) AS rn
    FROM stg_orders
)
SELECT
    order_id,
    customer_id,
    order_date,
    order_timestamp,
    NULLIF(ship_date, '') AS ship_date,
    NULLIF(delivery_date, '') AS delivery_date,
    UPPER(TRIM(country_code)) AS country_code,
    NULLIF(TRIM(shipping_city), '') AS shipping_city,
    COALESCE(NULLIF(TRIM(sales_channel), ''), 'Web Desktop') AS sales_channel,
    NULLIF(campaign_id, '') AS campaign_id,
    NULLIF(promo_code, '') AS promo_code,
    CASE LOWER(TRIM(order_status))
        WHEN 'delivered' THEN 'Delivered'
        WHEN 'shipped' THEN 'Shipped'
        WHEN 'processing' THEN 'Processing'
        WHEN 'cancelled' THEN 'Cancelled'
        WHEN 'returned' THEN 'Returned'
        WHEN 'partially returned' THEN 'Partially Returned'
        ELSE TRIM(order_status)
    END AS order_status,
    NULLIF(cancellation_reason, '') AS cancellation_reason,
    item_count,
    gross_subtotal_usd,
    discount_amount_usd,
    net_subtotal_usd,
    shipping_fee_usd,
    tax_amount_usd,
    COALESCE(order_total_usd, ROUND(net_subtotal_usd + shipping_fee_usd + tax_amount_usd, 2)) AS order_total_usd,
    cogs_total_usd,
    gross_profit_usd,
    warehouse_code
FROM deduped
WHERE rn = 1;

-- 5. Post-cleaning integrity check query (expect 0 rows returned!)
SELECT o.order_id, o.order_total_usd,
       ROUND(o.net_subtotal_usd + o.shipping_fee_usd + o.tax_amount_usd, 2) AS expected_total
FROM orders o
WHERE ABS(o.order_total_usd - ROUND(o.net_subtotal_usd + o.shipping_fee_usd + o.tax_amount_usd, 2)) > 0.01;

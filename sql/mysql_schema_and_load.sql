-- ============================================================================
-- GlobalShop Online — MySQL 8.0+ Schema, Bulk Load & Portfolio Queries
-- ============================================================================
-- DISCLAIMER: 100% SYNTHETIC DATASET. Not real customer or company data.
-- All emails use RFC 2606 reserved domains (@example.com / .org / .net).
-- ============================================================================

CREATE DATABASE IF NOT EXISTS globalshop_online
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE globalshop_online;

-- Drop in reverse FK order for clean re-runs
DROP TABLE IF EXISTS returns;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS marketing;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS countries;

-- 1. Countries
CREATE TABLE countries (
    country_code                CHAR(2)         NOT NULL,
    country_name                VARCHAR(60)     NOT NULL,
    region                      VARCHAR(30)     NOT NULL,
    sub_region                  VARCHAR(40)     NOT NULL,
    currency_code               CHAR(3)         NOT NULL,
    vat_tax_rate                DECIMAL(5,3)    NOT NULL,
    shipping_zone               VARCHAR(10)     NOT NULL,
    base_shipping_fee_usd       DECIMAL(8,2)    NOT NULL,
    avg_delivery_days           INT             NOT NULL,
    primary_warehouse           VARCHAR(10)     NOT NULL,
    market_tier                 VARCHAR(10)     NOT NULL,
    free_shipping_threshold_usd DECIMAL(8,2)    NOT NULL,
    is_eu_member                VARCHAR(3)      NOT NULL,
    PRIMARY KEY (country_code)
) ENGINE=InnoDB;

-- 2. Customers
CREATE TABLE customers (
    customer_id                 VARCHAR(12)     NOT NULL,
    first_name                  VARCHAR(50)     NOT NULL,
    last_name                   VARCHAR(50)     NOT NULL,
    full_name                   VARCHAR(100)    NOT NULL,
    email                       VARCHAR(120)    NULL,
    phone                       VARCHAR(30)     NULL,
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
    marketing_opt_in            VARCHAR(3)      NOT NULL,
    is_active                   VARCHAR(3)      NOT NULL,
    PRIMARY KEY (customer_id),
    UNIQUE KEY uq_customers_email (email),
    KEY idx_customers_country (country_code),
    KEY idx_customers_segment (customer_segment),
    CONSTRAINT fk_customers_country FOREIGN KEY (country_code) REFERENCES countries(country_code)
) ENGINE=InnoDB;

-- 3. Products
CREATE TABLE products (
    product_id                  VARCHAR(12)     NOT NULL,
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
    review_count                INT             NOT NULL,
    launch_date                 DATE            NOT NULL,
    is_discontinued             VARCHAR(3)      NOT NULL,
    supplier_name               VARCHAR(80)     NOT NULL,
    PRIMARY KEY (product_id),
    UNIQUE KEY uq_products_sku (sku),
    KEY idx_products_category (category)
) ENGINE=InnoDB;

-- 4. Marketing
CREATE TABLE marketing (
    campaign_id                 VARCHAR(12)     NOT NULL,
    campaign_name               VARCHAR(120)    NOT NULL,
    channel                     VARCHAR(30)     NOT NULL,
    target_region               VARCHAR(30)     NOT NULL,
    target_country_code         CHAR(2)         NULL,
    start_date                  DATE            NOT NULL,
    end_date                    DATE            NOT NULL,
    budget_usd                  DECIMAL(12,2)   NOT NULL,
    spend_usd                   DECIMAL(12,2)   NOT NULL,
    impressions                 INT             NOT NULL,
    clicks                      INT             NOT NULL,
    conversions                 INT             NOT NULL,
    attributed_revenue_usd      DECIMAL(12,2)   NOT NULL,
    ctr_pct                     DECIMAL(5,2)    NOT NULL,
    cpc_usd                     DECIMAL(8,2)    NOT NULL,
    cpa_usd                     DECIMAL(8,2)    NOT NULL,
    roas                        DECIMAL(6,2)    NOT NULL,
    campaign_status             VARCHAR(15)     NOT NULL,
    PRIMARY KEY (campaign_id),
    KEY idx_marketing_channel (channel),
    CONSTRAINT fk_marketing_country FOREIGN KEY (target_country_code) REFERENCES countries(country_code)
) ENGINE=InnoDB;

-- 5. Inventory
CREATE TABLE inventory (
    inventory_id                VARCHAR(12)     NOT NULL,
    product_id                  VARCHAR(12)     NOT NULL,
    warehouse_code              VARCHAR(10)     NOT NULL,
    warehouse_city              VARCHAR(40)     NOT NULL,
    warehouse_region            VARCHAR(30)     NOT NULL,
    stock_on_hand               INT             NOT NULL,
    stock_reserved              INT             NOT NULL,
    stock_available             INT             NOT NULL,
    safety_stock                INT             NOT NULL,
    reorder_level               INT             NOT NULL,
    reorder_quantity            INT             NOT NULL,
    lead_time_days              INT             NOT NULL,
    unit_cost_usd               DECIMAL(10,2)   NOT NULL,
    inventory_value_usd         DECIMAL(12,2)   NOT NULL,
    last_restock_date           DATE            NULL,
    next_restock_date           DATE            NULL,
    stock_status                VARCHAR(20)     NOT NULL,
    snapshot_date               DATE            NOT NULL,
    PRIMARY KEY (inventory_id),
    KEY idx_inventory_product (product_id),
    KEY idx_inventory_status (stock_status),
    CONSTRAINT fk_inventory_product FOREIGN KEY (product_id) REFERENCES products(product_id)
) ENGINE=InnoDB;

-- 6. Orders
CREATE TABLE orders (
    order_id                    VARCHAR(12)     NOT NULL,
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
    item_count                  INT             NOT NULL,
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
    KEY idx_orders_customer (customer_id),
    KEY idx_orders_date (order_date),
    KEY idx_orders_country (country_code),
    KEY idx_orders_status (order_status),
    KEY idx_orders_campaign (campaign_id),
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    CONSTRAINT fk_orders_country  FOREIGN KEY (country_code) REFERENCES countries(country_code),
    CONSTRAINT fk_orders_campaign FOREIGN KEY (campaign_id) REFERENCES marketing(campaign_id)
) ENGINE=InnoDB;

-- 7. Order_Items
CREATE TABLE order_items (
    order_item_id               VARCHAR(12)     NOT NULL,
    order_id                    VARCHAR(12)     NOT NULL,
    product_id                  VARCHAR(12)     NOT NULL,
    quantity                    INT             NOT NULL,
    unit_price_usd              DECIMAL(10,2)   NOT NULL,
    unit_cost_usd               DECIMAL(10,2)   NOT NULL,
    discount_pct                DECIMAL(4,2)    NOT NULL,
    gross_line_amount_usd       DECIMAL(12,2)   NOT NULL,
    discount_amount_usd         DECIMAL(12,2)   NOT NULL,
    line_total_usd              DECIMAL(12,2)   NOT NULL,
    line_cost_usd               DECIMAL(12,2)   NOT NULL,
    line_profit_usd             DECIMAL(12,2)   NOT NULL,
    is_returned                 VARCHAR(3)      NOT NULL,
    PRIMARY KEY (order_item_id),
    KEY idx_oi_order (order_id),
    KEY idx_oi_product (product_id),
    CONSTRAINT fk_oi_order   FOREIGN KEY (order_id) REFERENCES orders(order_id),
    CONSTRAINT fk_oi_product FOREIGN KEY (product_id) REFERENCES products(product_id)
) ENGINE=InnoDB;

-- 8. Payments
CREATE TABLE payments (
    payment_id                  VARCHAR(12)     NOT NULL,
    order_id                    VARCHAR(12)     NOT NULL,
    customer_id                 VARCHAR(12)     NOT NULL,
    payment_date                DATE            NOT NULL,
    payment_method              VARCHAR(35)     NOT NULL,
    card_brand                  VARCHAR(20)     NULL,
    payment_status              VARCHAR(25)     NOT NULL,
    currency_code               CHAR(3)         NOT NULL,
    order_total_usd             DECIMAL(12,2)   NOT NULL,
    amount_charged_usd          DECIMAL(12,2)   NOT NULL,
    refund_amount_usd           DECIMAL(12,2)   NOT NULL,
    net_collected_usd           DECIMAL(12,2)   NOT NULL,
    processing_fee_usd          DECIMAL(10,2)   NOT NULL,
    installments                INT             NOT NULL,
    transaction_ref             VARCHAR(25)     NULL,
    PRIMARY KEY (payment_id),
    UNIQUE KEY uq_payments_order (order_id),
    KEY idx_payments_customer (customer_id),
    KEY idx_payments_method (payment_method),
    CONSTRAINT fk_payments_order    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    CONSTRAINT fk_payments_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
) ENGINE=InnoDB;

-- 9. Returns
CREATE TABLE returns (
    return_id                   VARCHAR(12)     NOT NULL,
    order_id                    VARCHAR(12)     NOT NULL,
    order_item_id               VARCHAR(12)     NOT NULL,
    customer_id                 VARCHAR(12)     NOT NULL,
    product_id                  VARCHAR(12)     NOT NULL,
    return_request_date         DATE            NOT NULL,
    return_completed_date       DATE            NULL,
    quantity_returned           INT             NOT NULL,
    return_reason               VARCHAR(40)     NOT NULL,
    item_condition              VARCHAR(25)     NOT NULL,
    restockable                 VARCHAR(3)      NOT NULL,
    return_status               VARCHAR(15)     NOT NULL,
    refund_subtotal_usd         DECIMAL(12,2)   NOT NULL,
    refund_tax_usd              DECIMAL(10,2)   NOT NULL,
    refund_amount_usd           DECIMAL(12,2)   NOT NULL,
    refund_method               VARCHAR(30)     NOT NULL,
    customer_comment            VARCHAR(255)    NOT NULL,
    PRIMARY KEY (return_id),
    UNIQUE KEY uq_returns_order_item (order_item_id),
    KEY idx_returns_order (order_id),
    KEY idx_returns_product (product_id),
    CONSTRAINT fk_returns_order    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    CONSTRAINT fk_returns_item     FOREIGN KEY (order_item_id) REFERENCES order_items(order_item_id),
    CONSTRAINT fk_returns_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    CONSTRAINT fk_returns_product  FOREIGN KEY (product_id) REFERENCES products(product_id)
) ENGINE=InnoDB;

-- ============================================================================
-- BULK LOAD EXAMPLE (update path to your local data/csv_cleaned folder)
-- Requires: SET GLOBAL local_infile = 1;
-- ============================================================================
/*
LOAD DATA LOCAL INFILE 'data/csv_cleaned/countries.csv'
INTO TABLE countries FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'data/csv_cleaned/customers.csv'
INTO TABLE customers FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS
(customer_id, first_name, last_name, full_name, @email, @phone, gender, @dob,
 age_group, country_code, city, @postal, signup_date, acquisition_channel,
 customer_segment, loyalty_tier, marketing_opt_in, is_active)
SET email = NULLIF(@email, ''),
    phone = NULLIF(@phone, ''),
    date_of_birth = NULLIF(@dob, ''),
    postal_code = NULLIF(@postal, '');
*/

-- ============================================================================
-- SAMPLE PORTFOLIO ANALYTICAL QUERIES
-- ============================================================================

-- Q1: Monthly Revenue, Gross Profit & YoY Growth (excluding Cancelled)
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS month,
    COUNT(*) AS orders_count,
    ROUND(SUM(net_subtotal_usd), 2) AS net_merch_revenue,
    ROUND(SUM(gross_profit_usd), 2) AS gross_profit,
    ROUND(SUM(gross_profit_usd) / NULLIF(SUM(net_subtotal_usd), 0) * 100, 1) AS gross_margin_pct,
    ROUND(AVG(order_total_usd), 2) AS avg_order_value
FROM orders
WHERE order_status <> 'Cancelled'
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY month;

-- Q2: Category Performance & Return Rate
SELECT
    p.category,
    COUNT(oi.order_item_id) AS items_sold,
    SUM(CASE WHEN oi.is_returned = 'Yes' THEN 1 ELSE 0 END) AS items_returned,
    ROUND(SUM(CASE WHEN oi.is_returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*) * 100, 2) AS return_rate_pct,
    ROUND(SUM(oi.line_total_usd), 2) AS gross_item_rev,
    ROUND(SUM(oi.line_profit_usd), 2) AS item_profit
FROM order_items oi
JOIN orders o   ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status <> 'Cancelled'
GROUP BY p.category
ORDER BY gross_item_rev DESC;

-- Q3: Marketing Channel ROI / ROAS
SELECT
    channel,
    COUNT(*) AS campaigns,
    ROUND(SUM(spend_usd), 2) AS total_spend,
    ROUND(SUM(attributed_revenue_usd), 2) AS attributed_revenue,
    ROUND(SUM(attributed_revenue_usd) / NULLIF(SUM(spend_usd), 0), 2) AS blended_roas,
    ROUND(SUM(spend_usd) / NULLIF(SUM(conversions), 0), 2) AS blended_cpa
FROM marketing
GROUP BY channel
ORDER BY blended_roas DESC;

-- Q4: Inventory Reorder Alerts by Warehouse
SELECT
    i.warehouse_code,
    i.stock_status,
    COUNT(*) AS sku_count,
    ROUND(SUM(i.inventory_value_usd), 2) AS stock_value_usd
FROM inventory i
GROUP BY i.warehouse_code, i.stock_status
ORDER BY i.warehouse_code, sku_count DESC;

-- Q5: Revenue & Net Cash by Country
SELECT
    c.country_name,
    c.region,
    COUNT(DISTINCT o.order_id) AS orders_count,
    ROUND(SUM(p.net_collected_usd), 2) AS net_collected_usd,
    ROUND(SUM(p.refund_amount_usd), 2) AS refunded_usd
FROM orders o
JOIN countries c ON o.country_code = c.country_code
JOIN payments p  ON o.order_id = p.order_id
GROUP BY c.country_name, c.region
ORDER BY net_collected_usd DESC;

-- Q6: Top 10 Customers by Net Lifetime Spend (LTV)
SELECT
    c.customer_id,
    c.full_name,
    c.country_code,
    c.customer_segment,
    c.loyalty_tier,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(p.net_collected_usd), 2) AS net_ltv_usd
FROM customers c
JOIN orders o   ON c.customer_id = o.customer_id
JOIN payments p ON o.order_id = p.order_id
WHERE o.order_status <> 'Cancelled'
GROUP BY c.customer_id, c.full_name, c.country_code, c.customer_segment, c.loyalty_tier
ORDER BY net_ltv_usd DESC
LIMIT 10;

-- Q7: Payment Method Mix & Gateway Fee Rate
SELECT
    payment_method,
    COUNT(*) AS txns,
    ROUND(SUM(amount_charged_usd), 2) AS total_charged,
    ROUND(SUM(processing_fee_usd), 2) AS total_fees,
    ROUND(SUM(processing_fee_usd) / NULLIF(SUM(amount_charged_usd), 0) * 100, 2) AS effective_fee_pct
FROM payments
GROUP BY payment_method
ORDER BY total_charged DESC;

-- Q8: LLM-Ready Return Feedback View (join text comments with structured metadata)
CREATE OR REPLACE VIEW vw_llm_return_feedback AS
SELECT
    r.return_id,
    r.return_request_date,
    p.category,
    p.sub_category,
    p.brand,
    c.country_code,
    r.return_reason,
    r.item_condition,
    r.restockable,
    r.refund_amount_usd,
    r.customer_comment
FROM returns r
JOIN products p  ON r.product_id = p.product_id
JOIN customers c ON r.customer_id = c.customer_id;

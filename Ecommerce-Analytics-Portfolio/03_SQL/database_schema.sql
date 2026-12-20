-- ============================================================================
-- GlobalShop Online — MySQL 8.0+ Relational Database Schema
-- File: 03_SQL/database_schema.sql
-- DISCLAIMER: 100% SYNTHETIC DATASET. Not real customer or company data.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS globalshop_online
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE globalshop_online;

DROP TABLE IF EXISTS returns;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS marketing;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS countries;

-- 1. Countries (Dimension)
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

-- 2. Customers (Dimension)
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

-- 3. Products (Dimension)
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

-- 4. Marketing (Fact/Dim)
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

-- 5. Inventory (Snapshot Fact)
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

-- 6. Orders (Header Fact)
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

-- 7. Order_Items (Line Fact)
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

-- 8. Payments (1:1 Settlement Fact)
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

-- 9. Returns (Line-Item Return Fact)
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

-- Bulk load template (adjust path to 01_Dataset/cleaned/)
/*
SET GLOBAL local_infile = 1;
LOAD DATA LOCAL INFILE '01_Dataset/cleaned/countries.csv'
INTO TABLE countries FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;
*/

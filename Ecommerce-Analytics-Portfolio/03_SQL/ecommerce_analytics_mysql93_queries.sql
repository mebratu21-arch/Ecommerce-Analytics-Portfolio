-- ============================================================================
-- GlobalShop Online — MySQL 9.3 Complete Analytics Playbook (Topics 1–13)
-- Database : ecommerce_analytics
-- File     : 03_SQL/ecommerce_analytics_mysql93_queries.sql
-- Dataset  : 100% SYNTHETIC (GlobalShop Online, FY2024–FY2025, USD)
--
-- REVENUE INTEGRITY RULES APPLIED IN EVERY QUERY:
--   1. Never treat order_id (invoice) as a unique customer. Use COUNT(DISTINCT customer_id).
--   2. Exclude order_status = 'Cancelled' for demand/sales metrics.
--   3. Exclude oi.is_returned = 'Yes' when measuring net kept merchandise revenue.
--   4. Never SUM(orders.net_subtotal_usd) after joining orders -> order_items (1:N fan-out!).
-- ============================================================================

USE ecommerce_analytics;

-- ----------------------------------------------------------------------------
-- TOPIC 1: SELECT, WHERE, ORDER BY
-- Business Question: Which high-value, non-cancelled orders (>= $1,000 net)
-- occurred during peak Black Friday month (November 2025)?
-- ----------------------------------------------------------------------------
SELECT
    order_id,
    customer_id,
    order_date,
    country_code,
    order_status,
    net_subtotal_usd,
    order_total_usd
FROM orders
WHERE order_status IN ('Delivered', 'Partially Returned')
  AND order_date BETWEEN '2025-11-01' AND '2025-11-30'
  AND net_subtotal_usd >= 1000.00
ORDER BY net_subtotal_usd DESC
LIMIT 8;

-- ----------------------------------------------------------------------------
-- TOPIC 2: GROUP BY and HAVING
-- Business Question: Which markets achieved >= 500 non-cancelled orders AND
-- >= $200,000 in non-cancelled order demand (excl. tax/shipping)?
-- Note: WHERE filters rows BEFORE grouping; HAVING filters groups AFTER.
-- ----------------------------------------------------------------------------
SELECT
    o.country_code,
    COUNT(DISTINCT o.order_id)     AS valid_orders,
    COUNT(DISTINCT o.customer_id)  AS unique_customers,
    ROUND(SUM(o.net_subtotal_usd), 2) AS gross_demand_excl_cancel_usd
FROM orders o
WHERE o.order_status <> 'Cancelled'
GROUP BY o.country_code
HAVING COUNT(DISTINCT o.order_id) >= 500
   AND SUM(o.net_subtotal_usd) >= 200000.00
ORDER BY gross_demand_excl_cancel_usd DESC;

-- ----------------------------------------------------------------------------
-- TOPIC 3: COUNT, SUM, AVG, MIN, and MAX
-- Business Question: Compare total invoices vs. non-cancelled orders vs.
-- distinct buyers, and summarize kept line-item economics.
-- ----------------------------------------------------------------------------
SELECT
    COUNT(DISTINCT o.order_id) AS total_orders_all,
    COUNT(DISTINCT CASE WHEN o.order_status <> 'Cancelled' THEN o.order_id END) AS non_cancelled_orders,
    COUNT(DISTINCT o.customer_id) AS distinct_buyers_all,
    ROUND(SUM(CASE WHEN o.order_status <> 'Cancelled' AND oi.is_returned = 'No'
                   THEN oi.line_total_usd ELSE 0 END), 2) AS net_kept_revenue_usd,
    ROUND(AVG(CASE WHEN o.order_status <> 'Cancelled' AND oi.is_returned = 'No'
                   THEN oi.line_total_usd END), 2) AS avg_kept_line_usd,
    ROUND(MIN(CASE WHEN o.order_status <> 'Cancelled' AND oi.is_returned = 'No'
                   THEN oi.line_total_usd END), 2) AS min_kept_line_usd,
    ROUND(MAX(CASE WHEN o.order_status <> 'Cancelled' AND oi.is_returned = 'No'
                   THEN oi.line_total_usd END), 2) AS max_kept_line_usd
FROM orders o
INNER JOIN order_items oi
    ON o.order_id = oi.order_id;

-- ----------------------------------------------------------------------------
-- TOPIC 4: INNER JOIN, LEFT JOIN, and Multi-Table JOINs
-- Business Question: What % of registered customers in each acquisition
-- channel actually placed at least one non-cancelled order?
-- Note: Placing o.order_status <> 'Cancelled' inside the ON clause (not WHERE)
-- preserves zero-order prospects!
-- ----------------------------------------------------------------------------
SELECT
    c.acquisition_channel,
    COUNT(DISTINCT c.customer_id) AS registered_customers,
    COUNT(DISTINCT o.customer_id) AS ordering_customers,
    COUNT(DISTINCT c.customer_id) - COUNT(DISTINCT o.customer_id) AS non_converting_customers,
    ROUND(COUNT(DISTINCT o.customer_id) * 100.0 / NULLIF(COUNT(DISTINCT c.customer_id), 0), 1) AS conversion_pct
FROM customers c
LEFT JOIN orders o
    ON c.customer_id = o.customer_id
   AND o.order_status <> 'Cancelled'
GROUP BY c.acquisition_channel
ORDER BY conversion_pct DESC;

-- ----------------------------------------------------------------------------
-- TOPIC 5: CASE WHEN (Revenue Waterfall / Data Quality Classification)
-- Business Question: Reconcile EVERY line item into mutually exclusive buckets:
-- Cancelled, Returned, Open/In-Transit, and Completed & Kept Sales.
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN o.order_status = 'Cancelled' THEN '1. Cancelled (Excluded)'
        WHEN oi.is_returned = 'Yes'       THEN '2. Returned Line Items (Excluded)'
        WHEN o.order_status IN ('Processing', 'Shipped') THEN '3. In-Transit / Open'
        ELSE '4. Completed & Kept Sale'
    END AS revenue_bucket,
    COUNT(oi.order_item_id)        AS line_items,
    ROUND(SUM(oi.line_total_usd), 2)  AS merch_value_usd,
    ROUND(SUM(oi.line_profit_usd), 2) AS profit_value_usd
FROM orders o
INNER JOIN order_items oi
    ON o.order_id = oi.order_id
GROUP BY revenue_bucket
ORDER BY revenue_bucket;

-- ----------------------------------------------------------------------------
-- TOPIC 6: Subqueries
-- Business Question: Which customers spent MORE than the average buyer's
-- net kept merchandise spend (excl. Cancelled orders & Returned items)?
-- ----------------------------------------------------------------------------
SELECT
    c.customer_id,
    c.full_name,
    c.country_code,
    ROUND(SUM(oi.line_total_usd), 2) AS net_kept_spend_usd
FROM customers c
INNER JOIN orders o
    ON c.customer_id = o.customer_id
INNER JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status <> 'Cancelled'
  AND oi.is_returned = 'No'
GROUP BY c.customer_id, c.full_name, c.country_code
HAVING SUM(oi.line_total_usd) > (
    SELECT AVG(cust_spend)
    FROM (
        SELECT SUM(oi2.line_total_usd) AS cust_spend
        FROM orders o2
        INNER JOIN order_items oi2
            ON o2.order_id = oi2.order_id
        WHERE o2.order_status <> 'Cancelled'
          AND oi2.is_returned = 'No'
        GROUP BY o2.customer_id
    ) AS customer_totals
)
ORDER BY net_kept_spend_usd DESC
LIMIT 8;

-- ----------------------------------------------------------------------------
-- TOPIC 7: Common Table Expressions (CTEs)
-- Business Question: What is each country's net kept revenue and its share (%)
-- of its geographic region?
-- ----------------------------------------------------------------------------
WITH country_net AS (
    SELECT
        co.region,
        co.country_name,
        COUNT(DISTINCT o.order_id)    AS valid_orders,
        COUNT(DISTINCT o.customer_id) AS unique_buyers,
        SUM(oi.line_total_usd)        AS net_kept_rev
    FROM orders o
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    INNER JOIN countries co   ON o.country_code = co.country_code
    WHERE o.order_status <> 'Cancelled'
      AND oi.is_returned = 'No'
    GROUP BY co.region, co.country_name
),
region_tot AS (
    SELECT
        region,
        SUM(net_kept_rev) AS reg_rev
    FROM country_net
    GROUP BY region
)
SELECT
    cn.region,
    cn.country_name,
    cn.valid_orders,
    cn.unique_buyers,
    ROUND(cn.net_kept_rev, 2) AS net_kept_rev_usd,
    ROUND(cn.net_kept_rev * 100.0 / NULLIF(rt.reg_rev, 0), 1) AS share_of_region_pct
FROM country_net cn
INNER JOIN region_tot rt
    ON cn.region = rt.region
ORDER BY cn.net_kept_rev DESC
LIMIT 10;

-- ----------------------------------------------------------------------------
-- TOPIC 8: Window Functions — ROW_NUMBER, RANK, DENSE_RANK
-- Business Question: Identify the top 2 kept-revenue products within EACH
-- category, demonstrating tie-handling differences.
-- ----------------------------------------------------------------------------
WITH prod_sales AS (
    SELECT
        p.category,
        p.product_id,
        p.product_name,
        SUM(oi.quantity)       AS units_kept,
        SUM(oi.line_total_usd) AS net_rev
    FROM order_items oi
    INNER JOIN orders o   ON oi.order_id = o.order_id
    INNER JOIN products p ON oi.product_id = p.product_id
    WHERE o.order_status <> 'Cancelled'
      AND oi.is_returned = 'No'
    GROUP BY p.category, p.product_id, p.product_name
),
ranked AS (
    SELECT
        category,
        product_id,
        product_name,
        units_kept,
        net_rev,
        ROW_NUMBER() OVER (PARTITION BY category ORDER BY net_rev DESC) AS rn,
        RANK()       OVER (PARTITION BY category ORDER BY net_rev DESC) AS rnk,
        DENSE_RANK() OVER (PARTITION BY category ORDER BY net_rev DESC) AS drnk
    FROM prod_sales
)
SELECT
    category, product_id, product_name, units_kept,
    ROUND(net_rev, 2) AS net_rev_usd,
    rn, rnk, drnk
FROM ranked
WHERE rn <= 2
ORDER BY category, rn;

-- ----------------------------------------------------------------------------
-- TOPIC 9: Monthly & Yearly Revenue Analysis (with LAG & YTD Running Total)
-- Business Question: Track monthly net kept revenue, MoM % growth, and YTD.
-- ----------------------------------------------------------------------------
WITH monthly AS (
    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS ym,
        YEAR(o.order_date)                 AS yr,
        COUNT(DISTINCT o.order_id)         AS orders_cnt,
        SUM(oi.line_total_usd)             AS net_kept_rev,
        SUM(oi.line_profit_usd)            AS net_kept_profit
    FROM orders o
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status <> 'Cancelled'
      AND oi.is_returned = 'No'
    GROUP BY DATE_FORMAT(o.order_date, '%Y-%m'), YEAR(o.order_date)
)
SELECT
    ym,
    orders_cnt,
    ROUND(net_kept_rev, 2) AS net_kept_rev_usd,
    ROUND(LAG(net_kept_rev) OVER (ORDER BY ym), 2) AS prev_month_usd,
    ROUND((net_kept_rev - LAG(net_kept_rev) OVER (ORDER BY ym)) * 100.0
          / NULLIF(LAG(net_kept_rev) OVER (ORDER BY ym), 0), 1) AS mom_pct,
    ROUND(SUM(net_kept_rev) OVER (PARTITION BY yr ORDER BY ym), 2) AS ytd_rev_usd
FROM monthly
ORDER BY ym;

-- Yearly summary (FY2024 vs FY2025)
SELECT
    YEAR(o.order_date)            AS yr,
    COUNT(DISTINCT o.order_id)    AS orders_cnt,
    COUNT(DISTINCT o.customer_id) AS unique_buyers,
    ROUND(SUM(oi.line_total_usd), 2)  AS net_kept_rev_usd,
    ROUND(SUM(oi.line_profit_usd), 2) AS net_kept_profit_usd,
    ROUND(SUM(oi.line_profit_usd) * 100.0 / NULLIF(SUM(oi.line_total_usd), 0), 2) AS margin_pct
FROM orders o
INNER JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status <> 'Cancelled'
  AND oi.is_returned = 'No'
GROUP BY YEAR(o.order_date)
ORDER BY yr;

-- ----------------------------------------------------------------------------
-- TOPIC 10: Customer RFM Analysis (Recency, Frequency, Monetary)
-- Business Question: Segment active buyers as of 2025-12-31 for CRM targeting.
-- ----------------------------------------------------------------------------
WITH rfm_base AS (
    SELECT
        o.customer_id,
        DATEDIFF('2025-12-31', MAX(o.order_date)) AS recency_days,
        COUNT(DISTINCT o.order_id)                AS frequency,
        SUM(oi.line_total_usd)                    AS monetary
    FROM orders o
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status <> 'Cancelled'
      AND oi.is_returned = 'No'
    GROUP BY o.customer_id
),
scored AS (
    SELECT
        customer_id, recency_days, frequency, monetary,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC)     AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC)      AS m_score
    FROM rfm_base
),
segmented AS (
    SELECT
        *,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3                  THEN 'Loyal Customers'
            WHEN r_score >= 4 AND f_score <= 2                  THEN 'Recent / Promising'
            WHEN r_score <= 2 AND m_score >= 4                  THEN 'At-Risk High Value'
            ELSE 'Needs Attention'
        END AS rfm_segment
    FROM scored
)
SELECT
    rfm_segment,
    COUNT(*)                      AS customers,
    ROUND(AVG(recency_days), 1)   AS avg_recency_d,
    ROUND(AVG(frequency), 2)      AS avg_orders,
    ROUND(AVG(monetary), 2)       AS avg_monetary_usd,
    ROUND(SUM(monetary), 2)       AS total_rev_usd
FROM segmented
GROUP BY rfm_segment
ORDER BY total_rev_usd DESC;

-- ----------------------------------------------------------------------------
-- TOPIC 11: Product Performance (Revenue, Profit & Unit Return Rate)
-- Business Question: Which categories earn the most net kept profit while
-- accounting for unit-level returns?
-- ----------------------------------------------------------------------------
SELECT
    p.category,
    COUNT(DISTINCT p.product_id) AS active_skus,
    SUM(oi.quantity) AS total_units_ordered,
    SUM(CASE WHEN oi.is_returned = 'Yes' THEN oi.quantity ELSE 0 END) AS units_returned,
    ROUND(SUM(CASE WHEN oi.is_returned = 'No' THEN oi.line_total_usd ELSE 0 END), 2) AS net_kept_rev_usd,
    ROUND(SUM(CASE WHEN oi.is_returned = 'No' THEN oi.line_profit_usd ELSE 0 END), 2) AS net_kept_profit_usd,
    ROUND(SUM(CASE WHEN oi.is_returned = 'Yes' THEN oi.quantity ELSE 0 END) * 100.0
          / NULLIF(SUM(oi.quantity), 0), 2) AS unit_return_rate_pct
FROM order_items oi
INNER JOIN orders o   ON oi.order_id = o.order_id
INNER JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status <> 'Cancelled'
GROUP BY p.category
ORDER BY net_kept_profit_usd DESC;

-- ----------------------------------------------------------------------------
-- TOPIC 12: Repeat Customer Analysis
-- Business Question: How heavily does GlobalShop depend on repeat & power
-- buyers vs. one-time purchasers?
-- ----------------------------------------------------------------------------
WITH buyer_orders AS (
    SELECT
        o.customer_id,
        COUNT(DISTINCT o.order_id) AS valid_orders,
        SUM(oi.line_total_usd)     AS net_kept_rev
    FROM orders o
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status <> 'Cancelled'
      AND oi.is_returned = 'No'
    GROUP BY o.customer_id
)
SELECT
    CASE
        WHEN valid_orders = 1            THEN 'One-Time Buyer (1 order)'
        WHEN valid_orders BETWEEN 2 AND 4 THEN 'Repeat Buyer (2-4 orders)'
        ELSE 'Power Buyer (5+ orders)'
    END AS buyer_type,
    COUNT(*) AS unique_customers,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM buyer_orders), 1) AS customer_share_pct,
    ROUND(SUM(net_kept_rev), 2) AS net_kept_rev_usd,
    ROUND(SUM(net_kept_rev) * 100.0 / (SELECT SUM(net_kept_rev) FROM buyer_orders), 1) AS revenue_share_pct
FROM buyer_orders
GROUP BY buyer_type
ORDER BY net_kept_rev_usd DESC;

-- ----------------------------------------------------------------------------
-- TOPIC 13: YoY Customer Revenue Growth & Overall Ranking
-- Business Question: Who are the top-ranked customers by 2-year net kept
-- spend, and how did each grow from FY2024 to FY2025?
-- ----------------------------------------------------------------------------
WITH cust_yearly AS (
    SELECT
        c.customer_id,
        c.full_name,
        c.country_code,
        SUM(CASE WHEN YEAR(o.order_date) = 2024 THEN oi.line_total_usd ELSE 0 END) AS rev_2024,
        SUM(CASE WHEN YEAR(o.order_date) = 2025 THEN oi.line_total_usd ELSE 0 END) AS rev_2025,
        SUM(oi.line_total_usd) AS total_rev
    FROM customers c
    INNER JOIN orders o       ON c.customer_id = o.customer_id
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status <> 'Cancelled'
      AND oi.is_returned = 'No'
    GROUP BY c.customer_id, c.full_name, c.country_code
)
SELECT
    customer_id,
    full_name,
    country_code,
    ROUND(rev_2024, 2) AS rev_2024_usd,
    ROUND(rev_2025, 2) AS rev_2025_usd,
    ROUND((rev_2025 - rev_2024) * 100.0 / NULLIF(rev_2024, 0), 1) AS yoy_change_pct,
    ROUND(total_rev, 2) AS total_kept_usd,
    DENSE_RANK() OVER (ORDER BY total_rev DESC) AS overall_rank
FROM cust_yearly
ORDER BY total_rev DESC
LIMIT 8;

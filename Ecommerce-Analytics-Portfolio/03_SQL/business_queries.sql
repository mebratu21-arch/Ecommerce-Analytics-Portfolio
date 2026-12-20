-- ============================================================================
-- GlobalShop Online — Portfolio Business Analytics Queries (MySQL 8.0+)
-- File: 03_SQL/business_queries.sql
-- DISCLAIMER: 100% SYNTHETIC DATASET.
-- ============================================================================

USE globalshop_online;

-- Q1: Executive KPI Summary (FY2024 vs FY2025)
SELECT
    YEAR(o.order_date) AS fiscal_year,
    COUNT(*) AS valid_orders,
    ROUND(SUM(o.net_subtotal_usd), 2) AS net_merch_revenue_usd,
    ROUND(SUM(o.gross_profit_usd), 2) AS gross_profit_usd,
    ROUND(SUM(o.gross_profit_usd) / NULLIF(SUM(o.net_subtotal_usd), 0) * 100, 2) AS gross_margin_pct,
    ROUND(AVG(o.order_total_usd), 2) AS aov_usd
FROM orders o
WHERE o.order_status <> 'Cancelled'
GROUP BY YEAR(o.order_date)
ORDER BY fiscal_year;

-- Q2: Monthly Revenue Trend with MoM Growth % & Cumulative YTD (Window Functions)
WITH monthly AS (
    SELECT
        DATE_FORMAT(order_date, '%Y-%m') AS ym,
        YEAR(order_date) AS yr,
        ROUND(SUM(net_subtotal_usd), 2) AS revenue
    FROM orders
    WHERE order_status <> 'Cancelled'
    GROUP BY DATE_FORMAT(order_date, '%Y-%m'), YEAR(order_date)
)
SELECT
    ym,
    revenue,
    LAG(revenue) OVER (ORDER BY ym) AS prev_month_rev,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY ym)) / NULLIF(LAG(revenue) OVER (ORDER BY ym), 0) * 100, 1) AS mom_growth_pct,
    ROUND(SUM(revenue) OVER (PARTITION BY yr ORDER BY ym), 2) AS ytd_revenue
FROM monthly
ORDER BY ym;

-- Q3: Category Revenue, Margin & Return Rate
SELECT
    p.category,
    COUNT(oi.order_item_id) AS items_sold,
    SUM(CASE WHEN oi.is_returned = 'Yes' THEN 1 ELSE 0 END) AS returned_items,
    ROUND(SUM(CASE WHEN oi.is_returned = 'Yes' THEN 1 ELSE 0 END) / COUNT(*) * 100, 2) AS return_rate_pct,
    ROUND(SUM(oi.line_total_usd), 2) AS net_item_revenue_usd,
    ROUND(SUM(oi.line_profit_usd), 2) AS gross_profit_usd,
    ROUND(SUM(oi.line_profit_usd) / NULLIF(SUM(oi.line_total_usd), 0) * 100, 2) AS margin_pct
FROM order_items oi
JOIN orders o   ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status <> 'Cancelled'
GROUP BY p.category
ORDER BY net_item_revenue_usd DESC;

-- Q4: Top 10 Products by Profit Contribution (with Rank)
SELECT
    p.product_id,
    p.product_name,
    p.category,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.line_total_usd), 2) AS net_revenue_usd,
    ROUND(SUM(oi.line_profit_usd), 2) AS gross_profit_usd,
    DENSE_RANK() OVER (ORDER BY SUM(oi.line_profit_usd) DESC) AS profit_rank
FROM order_items oi
JOIN orders o   ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status <> 'Cancelled'
GROUP BY p.product_id, p.product_name, p.category
ORDER BY profit_rank
LIMIT 10;

-- Q5: Geographic Performance & Cancellation Rate
SELECT
    c.country_name,
    c.region,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN o.order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(SUM(CASE WHEN o.order_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*) * 100, 2) AS cancel_rate_pct,
    ROUND(SUM(p.net_collected_usd), 2) AS net_collected_usd,
    ROUND(SUM(p.refund_amount_usd), 2) AS total_refunds_usd
FROM orders o
JOIN countries c ON o.country_code = c.country_code
JOIN payments p  ON o.order_id = p.order_id
GROUP BY c.country_name, c.region
ORDER BY net_collected_usd DESC;

-- Q6: RFM Customer Segmentation Table (SQL Implementation)
WITH rfm_base AS (
    SELECT
        c.customer_id,
        c.full_name,
        c.country_code,
        DATEDIFF('2025-12-31', MAX(o.order_date)) AS recency_days,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(p.net_collected_usd), 2) AS monetary_usd
    FROM customers c
    JOIN orders o   ON c.customer_id = o.customer_id
    JOIN payments p ON o.order_id = p.order_id
    WHERE o.order_status <> 'Cancelled'
    GROUP BY c.customer_id, c.full_name, c.country_code
),
scored AS (
    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC)     AS f_score,
        NTILE(5) OVER (ORDER BY monetary_usd ASC)  AS m_score
    FROM rfm_base
)
SELECT
    customer_id,
    full_name,
    country_code,
    recency_days,
    frequency,
    monetary_usd,
    CONCAT(r_score, f_score, m_score) AS rfm_code,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'Recent / Promising'
        WHEN r_score <= 2 AND m_score >= 4 THEN 'At-Risk High Value'
        ELSE 'Needs Attention'
    END AS rfm_segment
FROM scored
ORDER BY monetary_usd DESC
LIMIT 25;

-- Q7: Marketing Channel ROAS, CTR, CPC, CPA
SELECT
    channel,
    COUNT(*) AS campaigns,
    ROUND(SUM(spend_usd), 2) AS total_spend_usd,
    SUM(impressions) AS impressions,
    SUM(clicks) AS clicks,
    SUM(conversions) AS conversions,
    ROUND(SUM(clicks) / NULLIF(SUM(impressions), 0) * 100, 2) AS ctr_pct,
    ROUND(SUM(spend_usd) / NULLIF(SUM(clicks), 0), 2) AS cpc_usd,
    ROUND(SUM(spend_usd) / NULLIF(SUM(conversions), 0), 2) AS cpa_usd,
    ROUND(SUM(attributed_revenue_usd) / NULLIF(SUM(spend_usd), 0), 2) AS blended_roas
FROM marketing
GROUP BY channel
ORDER BY blended_roas DESC;

-- Q8: Payment Method Mix & Effective Gateway Fee Rate
SELECT
    payment_method,
    COUNT(*) AS txns,
    ROUND(SUM(amount_charged_usd), 2) AS amount_charged_usd,
    ROUND(SUM(refund_amount_usd), 2) AS refunds_usd,
    ROUND(SUM(processing_fee_usd), 2) AS total_fees_usd,
    ROUND(SUM(processing_fee_usd) / NULLIF(SUM(amount_charged_usd), 0) * 100, 2) AS effective_fee_pct
FROM payments
GROUP BY payment_method
ORDER BY amount_charged_usd DESC;

-- Q9: Return Reason Recovery & Restockability
SELECT
    return_reason,
    COUNT(*) AS return_count,
    ROUND(SUM(refund_amount_usd), 2) AS total_refund_usd,
    ROUND(AVG(CASE WHEN restockable = 'Yes' THEN 100.0 ELSE 0.0 END), 1) AS restockable_pct
FROM returns
GROUP BY return_reason
ORDER BY total_refund_usd DESC;

-- Q10: Warehouse Inventory Reorder Alerts
SELECT
    i.warehouse_code,
    p.category,
    p.product_name,
    i.stock_on_hand,
    i.stock_available,
    i.reorder_level,
    i.reorder_quantity,
    i.stock_status,
    i.next_restock_date
FROM inventory i
JOIN products p ON i.product_id = p.product_id
WHERE i.stock_status IN ('Out of Stock', 'Low Stock')
ORDER BY i.stock_available ASC, p.category
LIMIT 30;

-- Q11: Customer Acquisition Cohort Retention (First Order Year-Month)
WITH first_orders AS (
    SELECT customer_id, DATE_FORMAT(MIN(order_date), '%Y-%m') AS cohort_ym
    FROM orders
    WHERE order_status <> 'Cancelled'
    GROUP BY customer_id
),
activity AS (
    SELECT
        o.customer_id,
        fo.cohort_ym,
        PERIOD_DIFF(DATE_FORMAT(o.order_date, '%Y%m'), REPLACE(fo.cohort_ym, '-', '')) AS month_idx
    FROM orders o
    JOIN first_orders fo ON o.customer_id = fo.customer_id
    WHERE o.order_status <> 'Cancelled'
)
SELECT
    cohort_ym,
    COUNT(DISTINCT CASE WHEN month_idx = 0 THEN customer_id END) AS m0_customers,
    COUNT(DISTINCT CASE WHEN month_idx = 1 THEN customer_id END) AS m1_retained,
    COUNT(DISTINCT CASE WHEN month_idx = 3 THEN customer_id END) AS m3_retained,
    COUNT(DISTINCT CASE WHEN month_idx = 6 THEN customer_id END) AS m6_retained
FROM activity
GROUP BY cohort_ym
ORDER BY cohort_ym;

-- Q12: LLM-Ready Return Feedback View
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

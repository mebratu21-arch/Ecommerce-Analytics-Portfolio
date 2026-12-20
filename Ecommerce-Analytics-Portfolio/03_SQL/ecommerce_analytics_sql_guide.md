# MySQL 9.3 `ecommerce_analytics` — Senior SQL & BI Analytics Playbook

> **Synthetic Data Notice:** Built for the 100% synthetic **GlobalShop Online** dataset (`FY2024–FY2025`, USD).
> **Files:** Schema DDL in [`ecommerce_analytics_mysql93_schema.sql`](ecommerce_analytics_mysql93_schema.sql) • Full query script in [`ecommerce_analytics_mysql93_queries.sql`](ecommerce_analytics_mysql93_queries.sql).
> **Execution Note:** MySQL 9.3 server is not installed on this local machine; all DDL uses strict **MySQL 9.3 syntax** (`utf8mb4_0900_ai_ci`, `InnoDB`, `CHECK`, `ENUM`, `CTE`, `WINDOW`), and every numeric output table below was **verified directly against `01_Dataset/cleaned/*.csv`**.

---

## Core Revenue-Integrity Rules (Read First!)

1. **Never treat `order_id` as a unique customer.** Always use `COUNT(DISTINCT customer_id)` for customer counts and `COUNT(DISTINCT order_id)` for invoice counts.
2. **Never assume every row is a completed sale.** Exclude `order_status = 'Cancelled'` before measuring demand or sales, and exclude `order_items.is_returned = 'Yes'` for **net kept revenue**.
3. **Prevent 1:N join fan-out.** Never `SUM(orders.net_subtotal_usd)` after joining `orders` to `order_items` (each order repeats once per item!). Aggregate order-level totals directly on `orders`, or item-level revenue using `order_items.line_total_usd`.
4. **Preserve honest `NULL`s.** `customers.email`, `phone`, `date_of_birth`, and `postal_code` remain nullable rather than fabricating PII.

---

## Database Schema Overview (`ecommerce_analytics`)

| Table | Rows | Primary Key | Foreign Keys | Key Indexes & Constraints |
|---|---:|---|---|---|
| `countries` | 25 | `country_code` | — | `idx_countries_region`, `CHECK vat_tax_rate BETWEEN 0 AND 0.5` |
| `customers` | 5,000 | `customer_id` | `country_code → countries` | `UNIQUE(email)`, `idx_customers_country`, `idx_customers_segment_tier` |
| `products` | 500 | `product_id` | — | `UNIQUE(sku)`, `CHECK price > 0`, `CHECK cost <= price` |
| `orders` | 20,000 | `order_id` | `customer_id`, `country_code` | `idx_orders_status_date`, `idx_orders_customer_date`, `CHECK status` |
| `order_items` | 50,684 | `order_item_id` | `order_id`, `product_id` | `idx_oi_order_returned`, `idx_oi_product_returned`, `CHECK quantity > 0` |

Two reusable views (`vw_active_sales_orders` and `vw_net_sales_order_items`) enforce revenue integrity centrally for BI dashboards and junior analysts.

---

## Topic-by-Topic SQL Walkthrough (1–13)

### 1. `SELECT`, `WHERE`, `ORDER BY`
- **Business Question:** Which high-value, non-cancelled orders (`≥ $1,000` net) occurred during Black Friday month (`2025-11`)?
- **Clause Breakdown:** `SELECT` chooses only needed columns; `WHERE` applies 3 predicates (`IN` for fulfilled statuses, `BETWEEN` for sargable index range scan on `order_date`, numeric threshold); `ORDER BY ... DESC` ranks highest orders first; `LIMIT 8` bounds output.
- **Verified Result Preview (top 3 of 8):**

| order_id | customer_id | order_date | country_code | order_status | net_subtotal_usd | order_total_usd |
|---|---|---|---|---|---:|---:|
| ORD-017496 | CUST-00551 | 2025-11-08 | CA | Delivered | $3,138.92 | $3,546.98 |
| ORD-017493 | CUST-02422 | 2025-11-08 | US | Delivered | $3,078.88 | $3,325.19 |
| ORD-018297 | CUST-01450 | 2025-11-26 | US | Delivered | $2,815.95 | $3,041.23 |

- **Business Insight:** Even early-November peak orders surpass `$3,000` net (`$3,547` billed), and `ORD-017560` / `ORD-017332` show why `Partially Returned` orders must be netted at the line-item level rather than treated as 100% kept.

---

### 2. `GROUP BY` and `HAVING`
- **Business Question:** Which countries generated `≥ 500` non-cancelled orders **and** `≥ $200,000` in non-cancelled demand?
- **Clause Breakdown:** `WHERE` strips `Cancelled` rows *before* grouping; `GROUP BY o.country_code` collapses orders into one row per market; `HAVING` filters *aggregated* groups (unlike `WHERE`, which cannot inspect `COUNT`/`SUM`).
- **Verified Result (11 qualifying markets, top 5 shown):**

| country_code | valid_orders | unique_customers | gross_demand_excl_cancel_usd |
|---|---:|---:|---:|
| US | 4,693 | 959 | $1,764,696.53 |
| GB | 1,988 | 397 | $760,299.92 |
| DE | 1,352 | 298 | $518,384.49 |
| CA | 1,328 | 285 | $507,913.32 |
| AU | 1,068 | 223 | $386,004.14 |

- **Business Insight:** Notice how `4,693` US orders came from just `959` unique customers (~4.9 orders/buyer!) — proving why `order_id` must never be mistaken for customer count.

---

### 3. `COUNT`, `SUM`, `AVG`, `MIN`, and `MAX`
- **Business Question:** Reconcile total invoices vs. non-cancelled orders vs. unique buyers, and summarize kept line-item economics.
- **Clause Breakdown:** Conditional aggregation (`CASE WHEN ... THEN ... END`) inside `COUNT(DISTINCT)`, `SUM`, `AVG`, `MIN`, and `MAX` lets one scan compare all orders vs. strictly kept items. Note `AVG`/`MIN`/`MAX` omit the `ELSE 0` so excluded rows stay `NULL` and do not pull averages toward zero!
- **Verified Result:**

| total_orders_all | non_cancelled_orders | distinct_buyers_all | net_kept_revenue_usd | avg_kept_line_usd | min_kept_line_usd | max_kept_line_usd |
|---:|---:|---:|---:|---:|---:|---:|
| 20,000 | 18,687 | 3,979 | $6,548,551.11 | $147.24 | $6.79 | $3,119.96 |

- **Business Insight:** Of `20,000` invoices, `1,313` (6.56%) were cancelled. Across the remaining orders, the average *kept* line item is `$147.24`, spanning `$6.79` stationery accessories up to `$3,119.96` multi-unit electronics lines.

---

### 4. `INNER JOIN`, `LEFT JOIN`, and Multi-Table JOINs
- **Business Question:** What percentage of registered customers in each acquisition channel placed at least one non-cancelled order?
- **Clause Breakdown:** `LEFT JOIN` keeps all `5,000` registered customers from `customers`. Placing `AND o.order_status <> 'Cancelled'` inside the **`ON` clause** (not `WHERE`) is critical — putting it in `WHERE` would accidentally turn the `LEFT JOIN` into an `INNER JOIN` and hide non-converting prospects!
- **Verified Result:**

| acquisition_channel | registered_customers | ordering_customers | non_converting_customers | conversion_pct |
|---|---:|---:|---:|---:|
| Affiliate | 252 | 201 | 51 | 79.8% |
| Referral | 405 | 320 | 85 | 79.0% |
| Social Media | 1,006 | 794 | 212 | 78.9% |
| Paid Search | 1,107 | 871 | 236 | 78.7% |
| Organic Search | 1,187 | 929 | 258 | 78.3% |
| Email | 494 | 383 | 111 | 77.5% |
| Direct | 549 | 423 | 126 | 77.0% |

- **Business Insight:** Registration-to-order conversion is consistently strong (`77.0%–79.8%`), yet **1,079** registered accounts never placed a non-cancelled order — a prime audience for welcome-offer remarketing.

---

### 5. `CASE WHEN` (Revenue Reconciliation Waterfall)
- **Business Question:** Classify every `order_items` row into mutually exclusive revenue buckets so finance and BI teams reconcile seamlessly.
- **Clause Breakdown:** `CASE WHEN` evaluates conditions top-down (`Cancelled` first, then `Returned`, then `Processing`/`Shipped`, else `Completed & Kept`).
- **Verified Result:**

| revenue_bucket | line_items | merch_value_usd | profit_value_usd |
|---|---:|---:|---:|
| 1. Cancelled (Excluded) | 3,322 | $538,715.73 | $256,277.47 |
| 2. Returned Line Items (Excluded) | 2,888 | $455,010.05 | $224,976.46 |
| 3. In-Transit / Open | 592 | $88,497.39 | $43,180.50 |
| 4. Completed & Kept Sale | 43,882 | $6,460,053.72 | $3,096,107.56 |

- **Business Insight:** Treating all 50,684 line items as "sales" would overstate net kept merchandise revenue by **nearly `$1.0M` (`$993,725.78` in cancelled + returned merchandise!)**. Notice `$6,460,053.72 + $88,497.39 = $6,548,551.11` matches Topic 3 to the exact penny.

---

### 6. Subqueries
- **Business Question:** Which customers exceeded the average customer's net kept lifetime spend?
- **Clause Breakdown:** The inner derived table (`customer_totals`) computes spend per buyer; the middle scalar subquery computes `AVG(cust_spend)`; `HAVING SUM(...) > (...)` filters to above-average buyers.
- **Verified Result (top 4):**

| customer_id | full_name | country_code | net_kept_spend_usd |
|---|---|---|---:|
| CUST-04195 | Ella Kim | GB | $18,275.47 |
| CUST-01601 | Tomas Nielsen | PL | $17,951.95 |
| CUST-03137 | Max Lindqvist | SE | $16,272.19 |
| CUST-04885 | Sofia Schneider | CH | $16,218.67 |

- **Business Insight:** High-LTV buyers aren't limited to the US — top VIPs span GB, PL, SE, and CH, validating localized European fulfillment (`WH-EU`).

---

### 7. Common Table Expressions (CTEs)
- **Business Question:** What is each country's net kept revenue and percentage share of its geographic region?
- **Clause Breakdown:** `country_net` aggregates at country grain; `region_tot` rolls that up to region grain; the final `SELECT` joins both CTEs cleanly with `NULLIF(..., 0)` protecting against division by zero.
- **Verified Result (top 5):**

| region | country_name | valid_orders | unique_buyers | net_kept_rev_usd | share_of_region_pct |
|---|---|---:|---:|---:|---:|
| North America | United States | 4,617 | 958 | $1,640,833.83 | 77.8% |
| Europe | United Kingdom | 1,961 | 396 | $717,566.16 | 24.2% |
| Europe | Germany | 1,335 | 297 | $487,855.84 | 16.5% |
| North America | Canada | 1,310 | 284 | $468,936.97 | 22.2% |
| Asia-Pacific | Australia | 1,054 | 223 | $364,922.14 | 30.7% |

- **Business Insight:** North America is highly concentrated (US = 77.8%), while Europe is balanced across GB (24.2%), DE (16.5%), FR (11.6%), and peers — meaning Europe rewards multi-country localization.

---

### 8. Window Functions (`ROW_NUMBER`, `RANK`, `DENSE_RANK`)
- **Business Question:** Find the top 2 kept-revenue products within every category and compare tie-handling functions.
- **Clause Breakdown:** `PARTITION BY category ORDER BY net_rev DESC` resets rankings per category. `ROW_NUMBER()` assigns unique sequential numbers (1,2,3); `RANK()` skips after ties (1,1,3); `DENSE_RANK()` does not skip (1,1,2). Filtering `WHERE rn <= 2` in an outer query is required because window functions execute *after* `WHERE`.
- **Verified Result (sample):**

| category | product_id | product_name | units_kept | net_rev_usd | rn | rnk | drnk |
|---|---|---|---:|---:|---:|---:|---:|
| Pet Supplies | PROD-0474 | PetHaven Interactive Dog Bed Medium | 236 | $29,743.87 | 1 | 1 | 1 |
| Pet Supplies | PROD-0486 | CozyPaws Breathable Dog Bed Medium | 179 | $20,997.76 | 2 | 2 | 2 |
| Sports & Outdoors | PROD-0332 | TrailPeak Adjustable Travel Tumbler | 746 | $284,662.09 | 1 | 1 | 1 |
| Sports & Outdoors | PROD-0377 | FlexForm Adjustable Foam Roller | 434 | $86,739.01 | 2 | 2 | 2 |
| Toys & Games | PROD-0448 | PieceCraft Creative 3D Globe Puzzle | 741 | $96,753.87 | 1 | 1 | 1 |
| Toys & Games | PROD-0453 | WonderNest Family Play Kitchen Set | 199 | $24,791.61 | 2 | 2 | 2 |

- **Business Insight:** Category demand is skewed toward hero SKUs (e.g., `PROD-0332` generates >3× the #2 Sports SKU), so hero SKUs warrant higher safety-stock thresholds.

---

### 9. Monthly & Yearly Revenue Analysis (`LAG` + Running YTD)
- **Business Question:** Track monthly net kept revenue, Month-over-Month % growth, and cumulative Year-to-Date revenue.
- **Clause Breakdown:** `LAG(net_kept_rev) OVER (ORDER BY ym)` pulls the previous month's revenue; `SUM(...) OVER (PARTITION BY yr ORDER BY ym)` resets YTD totals every January.
- **Verified Yearly Totals:**

| year | orders_cnt | unique_buyers | net_kept_rev_usd | net_kept_profit_usd | margin_pct |
|---|---:|---:|---:|---:|---:|
| 2024 | 8,354 | 2,329 | $2,951,494.68 | $1,414,938.19 | 47.94% |
| 2025 | 10,053 | 3,483 | $3,597,056.43 | $1,724,349.87 | 47.94% |

- **Sample Monthly Output (`2024-01` to `2024-06`):**

| ym | orders_cnt | net_kept_rev_usd | prev_month_usd | mom_pct | ytd_rev_usd |
|---|---:|---:|---:|---:|---:|
| 2024-01 | 528 | $185,745.39 | NULL | NULL | $185,745.39 |
| 2024-02 | 500 | $166,657.85 | $185,745.39 | -10.3% | $352,403.24 |
| 2024-03 | 568 | $188,804.65 | $166,657.85 | +13.3% | $541,207.89 |
| 2024-04 | 618 | $233,761.21 | $188,804.65 | +23.8% | $774,969.10 |
| 2024-05 | 665 | $241,462.22 | $233,761.21 | +3.3% | $1,016,431.32 |
| 2024-06 | 594 | $209,825.95 | $241,462.22 | -13.1% | $1,226,257.27 |

- **Business Insight:** Revenue grew **+21.9% YoY** with rock-steady **47.94%** gross margin — meaning growth was healthy and *not* bought by destructive discounting.

---

### 10. Customer RFM Analysis
- **Business Question:** Score every active buyer on Recency, Frequency, and Monetary value (as of `2025-12-31`) to prioritize retention campaigns.
- **Clause Breakdown:** `rfm_base` calculates `DATEDIFF`, `COUNT(DISTINCT order_id)`, and kept `SUM(line_total_usd)`; `NTILE(5)` splits buyers into quintiles (5 = best); `CASE WHEN` assigns CRM segments.
- **Verified Result:**

| rfm_segment | customers | avg_recency_d | avg_orders | avg_monetary_usd | total_rev_usd |
|---|---:|---:|---:|---:|---:|
| Champions | 746 | 22.2 | 10.77 | $3,951.15 | $2,947,554.81 |
| Loyal Customers | 885 | 53.9 | 5.26 | $1,783.98 | $1,578,824.23 |
| At-Risk High Value | 423 | 234.7 | 5.64 | $2,569.20 | $1,086,771.22 |
| Needs Attention | 1,422 | 255.0 | 1.91 | $524.09 | $745,256.81 |
| Recent / Promising | 433 | 24.7 | 1.44 | $439.13 | $190,144.04 |

- **Business Insight:** **423 `At-Risk High Value` customers** previously spent `$1.09M` (`$2,569` avg!) but haven't ordered in ~8 months — the single highest-ROI win-back target.

---

### 11. Product Performance (Net Kept Revenue & Return Rate)
- **Business Question:** Which product categories deliver the strongest net kept profit after subtracting returned units?
- **Clause Breakdown:** Joins `order_items → orders → products`, excludes `Cancelled` orders, and uses conditional `SUM(CASE WHEN ...)` to separate returned units from kept revenue/profit.
- **Verified Result:**

| category | active_skus | total_units_ordered | units_returned | net_kept_rev_usd | net_kept_profit_usd | unit_return_rate_pct |
|---|---:|---:|---:|---:|---:|---:|
| Electronics | 85 | 11,614 | 670 | $2,587,139.31 | $979,365.83 | 5.77% |
| Apparel & Fashion | 90 | 13,861 | 1,691 | $1,022,715.83 | $602,468.07 | 12.20% |
| Sports & Outdoors | 60 | 8,835 | 510 | $1,012,720.73 | $496,975.36 | 5.77% |
| Home & Kitchen | 80 | 11,557 | 598 | $878,155.26 | $430,926.64 | 5.17% |
| Beauty & Personal Care | 65 | 8,060 | 282 | $396,943.52 | $269,506.85 | 3.50% |
| Toys & Games | 40 | 5,999 | 188 | $333,484.19 | $179,862.28 | 3.13% |
| Pet Supplies | 35 | 4,782 | 156 | $213,403.76 | $122,479.00 | 3.26% |
| Books & Stationery | 45 | 5,289 | 112 | $103,988.51 | $57,704.03 | 2.12% |

- **Business Insight:** `Apparel & Fashion` leads unit volume (`13,861`) and margin %, yet **1,691 units returned (12.20%)** — cutting Apparel returns in half would recapture substantial profit.

---

### 12. Repeat Customer Analysis
- **Business Question:** What share of customers vs. revenue comes from one-time, repeat, and power buyers?
- **Clause Breakdown:** `buyer_orders` rolls kept orders to customer grain; outer `CASE WHEN` buckets buyers and scalar subqueries compute exact share percentages.
- **Verified Result:**

| buyer_type | unique_customers | customer_share_pct | net_kept_rev_usd | revenue_share_pct |
|---|---:|---:|---:|---:|
| Power Buyer (5+ orders) | 1,391 | 35.6% | $4,611,546.06 | 70.4% |
| Repeat Buyer (2–4 orders) | 1,569 | 40.1% | $1,599,283.93 | 24.4% |
| One-Time Buyer (1 order) | 949 | 24.3% | $337,721.12 | 5.2% |

- **Business Insight:** Classic retention leverage: **35.6%** of buyers drive **70.4%** of kept revenue (`$4.61M`), while one-time buyers contribute just **5.2%**.

---

### 13. Revenue Growth & Overall Customer Ranking
- **Business Question:** Rank the top customers by 2-year net kept spend and show FY2024 vs. FY2025 comparison.
- **Clause Breakdown:** `cust_yearly` pivots FY2024 and FY2025 spend cleanly with conditional `SUM(CASE WHEN YEAR(...))`; `DENSE_RANK() OVER (ORDER BY total_rev DESC)` assigns global ranks.
- **Verified Result (top 6):**

| customer_id | full_name | country_code | rev_2024_usd | rev_2025_usd | total_kept_usd | overall_rank |
|---|---|---|---:|---:|---:|---:|
| CUST-04195 | Ella Kim | GB | $8,954.16 | $9,321.31 | $18,275.47 | 1 |
| CUST-01601 | Tomas Nielsen | PL | $10,364.61 | $7,587.34 | $17,951.95 | 2 |
| CUST-03137 | Max Lindqvist | SE | $10,496.55 | $5,775.64 | $16,272.19 | 3 |
| CUST-04885 | Sofia Schneider | CH | $9,983.37 | $6,235.30 | $16,218.67 | 4 |
| CUST-01330 | Abigail Wright | US | $11,025.07 | $4,748.84 | $15,773.91 | 5 |
| CUST-01464 | Klara Jackson | GB | $12,180.18 | $3,554.06 | $15,734.24 | 6 |

- **Business Insight:** Even among top-ranked lifetime spenders, several accounts (`CUST-01464`, `CUST-01330`) dropped sharply in FY2025 — showing why **YoY customer trend** is just as important as cumulative LTV for proactive VIP account management.

# Power BI Executive Dashboard Blueprint — GlobalShop Online

> **Honesty & `.pbix` Transparency Note:** Microsoft Power BI `.pbix` is a closed proprietary binary format generated exclusively by **Power BI Desktop**. No fake/corrupted `.pbix` file has been created. This folder provides the complete, ready-to-import Power Query script ([`power_query_import.m`](power_query_import.m)), verified DAX library ([`dax_measures.dax`](dax_measures.dax)), custom corporate theme ([`powerbi_theme.json`](powerbi_theme.json)), and exact 4-page CEO blueprint below.
>
> **Synthetic Data Notice:** All benchmark KPIs below are computed directly from the 100% synthetic `01_Dataset/cleaned/` dataset (`FY2024–FY2025`, USD). Zero numbers are fabricated.

---

## 1. Data Import (Python CSVs or MySQL 9.3)
- **Option A — Cleaned CSVs (Recommended for fast setup):** Open Power BI Desktop → **Transform data → Manage Parameters → New Parameter** named `DataFolder` pointing to `Ecommerce-Analytics-Portfolio\01_Dataset\cleaned\`. Use the M scripts in [`power_query_import.m`](power_query_import.m) to load `countries`, `customers`, `products`, `orders`, and `order_items`.
- **Option B — MySQL 9.3 (`ecommerce_analytics`):** Get Data → **MySQL database**, connect to `localhost` / `ecommerce_analytics`, and import the 5 tables (or views `vw_active_sales_orders` & `vw_net_sales_order_items`).
- **Best Practice:** Create an empty `_Measures` table (`Home → Enter Data → Load`) to hold all DAX measures cleanly, organized into display folders (`Revenue`, `Customers`, `Time Intelligence`, `Risk & Returns`, `Products`).

---

## 2. Star-Schema Architecture & Relationships

```mermaid
flowchart LR
    DateTable["DateTable<br/>(2024-01-01..2025-12-31)"] -->|"1 : * (Single)"| Orders["orders<br/>(20,000 header rows)"]
    Countries["countries<br/>(25 markets)"] -->|"1 : * (Single)"| Orders
    Countries -.->|"1 : * (Inactive)"| Customers["customers<br/>(5,000 rows)"]
    Customers -->|"1 : * (Single)"| Orders
    Orders -->|"1 : * (Single)"| OrderItems["order_items<br/>(50,684 line rows)"]
    Products["products<br/>(500 SKUs)"] -->|"1 : * (Single)"| OrderItems
```

### Relationship Rules (Why Single-Direction `1 : *`?)
| From (`1` Side) | To (`*` Side) | Key Column | Cross-Filter | Active | Why |
|---|---|---|---|---|---|
| `DateTable` | `orders` | `Date` → `order_date` | Single | Yes | Flows time filters to `orders` and downstream to `order_items`. |
| `customers` | `orders` | `customer_id` | Single | Yes | Flows segment, loyalty, and acquisition filters to sales. |
| `countries` | `orders` | `country_code` | Single | Yes | Filters sales by **shipping destination** (exact geo revenue). |
| `countries` | `customers` | `country_code` | Single | **No** | Prevents ambiguous circular path (`countries → customers → orders`). |
| `orders` | `order_items` | `order_id` | Single | Yes | Core header-to-line grain bridge (`1 : *`). |
| `products` | `order_items` | `product_id` | Single | Yes | Filters line-item revenue/profit by category, sub-category, brand. |

**Why avoid bi-directional filtering?** Bi-directional relationships hurt VertiPaq performance, introduce ambiguity, and can silently double-count totals. Keep relationships **Single** and handle cross-grain questions explicitly in DAX (as done in `[Orders with Kept Items]`).

---

## 3. Date Table Setup
Create `DateTable` using the DAX definition in [`dax_measures.dax`](dax_measures.dax):
1. Select **Table tools → Mark as date table → `DateTable[Date]`**.
2. Set **Sort by column**:
   - `MonthName` → sort by `MonthNum`
   - `YearMonth` → sort by `YearMonthSort`
   - `Quarter` → sort by `QuarterSort`
   - `Weekday` → sort by `WeekdayNum`
3. Hide technical sort columns (`MonthNum`, `YearMonthSort`, `QuarterSort`, `WeekdayNum`) from Report View.

---

## 4. Verified DAX KPI Benchmarks (GlobalShop Online, All 24 Months)

| Measure | Verified Value | Common Formula Mistake Avoided |
|---|---:|---|
| `[Total Revenue]` (Net Kept Merch) | **$6,548,551.11** | Does NOT sum cancelled orders or returned items, nor `orders` after joining `order_items`. |
| `[Total Gross Profit]` / `[Gross Margin %]` | **$3,139,288.06 (47.9%)** | Computed at `order_items` grain, excluding cancelled & returned items. |
| `[Total Orders]` (excl. Cancelled) | **18,687** (`1,313` cancelled) | Excludes `Cancelled` rows; uses `DISTINCTCOUNT(order_id)`. |
| `[Total Customers]` (valid buyers) | **3,921** | Never confuses invoice count (`18,687`) with customer count (`3,921`). |
| `[Average Order Value]` | **$355.76** (billed: `$431.56`) | Divides kept revenue by `[Orders with Kept Items]`, never row count (`50,684`). |
| `[Monthly Revenue]` (`2025-12`) | **$419,264.13** | Uses `DateTable[YearMonth]` sorted chronologically. |
| `[Previous Month Revenue]` (`2025-12`) | **$529,155.49** (`2025-11`) | Uses `DATEADD(DateTable[Date], -1, MONTH)` on marked contiguous DateTable. |
| `[Revenue Growth %]` (`2025-12` MoM) | **-20.8%** (`2025-11`: **+76.4%**) | Returns `BLANK()` instead of `-100%` or `#DIV/0` when prior month is empty. |
| `[Repeat Customer Rate]` | **76.0%** (`2,979 / 3,921`) | Uses `COUNTROWS(FILTER(VALUES(customer_id), ... >= 2))` with context transition. |
| `[Top 10 Products Revenue]` | **$1,413,960.57 (21.6%)** | Uses `KEEPFILTERS(TOPN(10, ALLSELECTED(...)))` so bars keep individual values. |
| `[Item Return Rate %]` | **6.1%** | Denominator excludes `Cancelled` orders to isolate genuine post-delivery returns. |

---

## 5. Executive 4-Page Dashboard Design (`16:9`, `1280 × 720px`)

Apply [`powerbi_theme.json`](powerbi_theme.json) (**Navy `#1B365D`**, **Steel `#2E6B9E`**, **Teal `#14B8A6`**, **Amber `#D97706`**, light gray canvas `#F8FAFC`, white rounded visual cards).

### Global Slicer Bar (Top Header Band on Every Page — Sync Slicers Enabled)
- **Date Range** (`DateTable[Date]` slider / `Year` buttons: `2024`, `2025`)
- **Region / Country** (`countries[region]`, `countries[country_name]` dropdown)
- **Category** (`products[category]` dropdown)
- **Sales Channel** (`orders[sales_channel]` dropdown)

### PAGE 1: Executive Overview (CEO Landing Page — 5-Second Read)
- **Top Row (5 KPI Cards):** `[Total Revenue]` (+ YoY % callout), `[Gross Margin %]`, `[Total Orders]`, `[Total Customers]`, `[Average Order Value]`.
- **Main Left (Line Chart):** `[Monthly Revenue]` vs `[Prior Year Revenue]` across `DateTable[MonthName]` — highlights Q4 seasonality & +21.9% YoY growth.
- **Main Right (Clustered Bar Chart):** `[Total Revenue]` by `products[category]` with `[Gross Margin %]` in tooltip.
- **Bottom Left (Donut Chart):** Revenue by `countries[region]`.
- **Bottom Right (Horizontal Bar / Callout Cards):** `[Repeat Customer Rate]` gauge + `[Cancel Rate %]` + `[Item Return Rate %]` risk strip.

### PAGE 2: Sales & Revenue Analysis
- **Top Row (4 KPI Cards):** `[Monthly Revenue]`, `[Previous Month Revenue]`, `[Revenue Growth %]`, `[YTD Revenue]`.
- **Left (Line + Column Combo Chart):** Columns = `[Monthly Revenue]`, Line = `[Revenue Growth %]` (MoM) over `DateTable[YearMonth]`.
- **Right (Waterfall / Stacked Bar):** Order Status Revenue Reconciliation (`Delivered`, `Partially Returned`, `Returned`, `Cancelled`, `Open`).
- **Bottom Left (Bar Chart):** `[Billed AOV]` vs `[Average Order Value]` by `orders[sales_channel]`.
- **Bottom Right (Matrix Table):** Monthly table with conditional-formatted data bars (`YearMonth`, `Orders`, `Revenue`, `Prev Month`, `MoM %`, `Gross Margin %`).

### PAGE 3: Customer Segmentation
- **Top Row (4 KPI Cards):** `[Total Customers]`, `[Repeat Customers]`, `[Repeat Customer Rate]`, Avg Revenue per Customer (`DIVIDE([Total Revenue], [Total Customers])`).
- **Top Left (Treemap):** `[Total Revenue]` by `customers[customer_segment]` (`VIP`, `Regular`, `At-Risk`, `Occasional`, `New`).
- **Top Right (Clustered Column Chart):** Customer Count vs `[Total Revenue]` by `customers[loyalty_tier]` (`Platinum`, `Gold`, `Silver`, `Bronze`).
- **Bottom Left (100% Stacked Bar Chart):** `acquisition_channel` mix split by `customer_segment`.
- **Bottom Right (Detail Table + Drill-Through Enabled):** Customer LTV list (`customer_id`, `full_name`, `country_code`, `loyalty_tier`, `[Total Orders]`, `[Total Revenue]`) — right-click any customer to drill through!

### PAGE 4: Product & Country Performance
- **Top Left (Filled Map / Bubble Map):** `countries[country_name]` → bubble size = `[Total Revenue]`, color saturation = `[Item Return Rate %]` (set Data Category = `Country` on `country_name`).
- **Top Right (Horizontal Bar Chart):** **`[Top 10 Products Revenue]`** (`products[product_name]`), sorted descending with `$K` data labels.
- **Bottom Left (Scatter Chart):** Product Category Portfolio — X = `[Total Revenue]`, Y = `[Gross Margin %]`, Bubble Size = `[Item Return Rate %]` (exposes Electronics = high rev/low margin vs Apparel = high margin/high return risk!).
- **Bottom Right (Matrix with Conditional Formatting):** Region → Country → Top Brand hierarchy showing `Orders`, `Revenue`, `Margin %`, `Return Rate %`.

---

## 6. Interactive Features: Drill-Through & Custom Tooltips
1. **Drill-Through Page (`_Customer_Profile`, hidden tab):**
   - Drag `customers[customer_id]` into **Add drill-through fields here**.
   - Show customer metadata card (`full_name`, `country_code`, `city`, `signup_date`, `loyalty_tier`), personal KPI cards (`[Total Orders]`, `[Total Revenue]`, `[Average Order Value]`), monthly spend bar chart, and exact order-line history table.
   - Add a **Back** arrow button (`Insert → Buttons → Back`).
2. **Report-Page Tooltip (`_TT_Category`, hidden tab, Canvas = `Tooltip` `320 × 240px`):**
   - Enable **Page information → Allow use as tooltip = ON**.
   - Display `[Total Revenue]`, `[Gross Margin %]`, `[Item Return Rate %]`, `[Orders with Kept Items]`, and a mini sparkline of `[Monthly Revenue]`.
   - Attach it on Page 1 & Page 4 charts under **Format visual → General → Tooltips → Page = `_TT_Category`**.

---

## 7. Visual Design Checklist for CEO Presentations
- **Max 5–6 visuals per page** with generous white space (`12–16px` gutter between cards).
- **Consistent color encoding:** Navy = Revenue, Teal = Profit/Positive Growth, Amber = Returns/Warnings, Red = Cancellations/Negative Variance.
- **Clear dynamic subtitles:** Use `[Selected Date Label]` so executives never misread filtered screenshots.
- **Zero clutter:** Turn off redundant axis titles, use clean `$#,##0` / `$0.0M` display units, and sort every bar chart descending.
- **Accessibility:** Minimum `9.5pt` Segoe UI font, high foreground/background contrast (`#1E293B` on `#FFFFFF`).

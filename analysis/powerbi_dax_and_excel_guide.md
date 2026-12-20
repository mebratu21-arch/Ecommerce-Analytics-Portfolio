# Power BI DAX & Excel 365 Integration Guide — GlobalShop Online

> **SYNTHETIC DATA NOTICE:** All formulas reference the cleaned **GlobalShop Online** dataset (`data/csv_cleaned/` or `GlobalShop_Online_Cleaned.xlsx`).

---

## 1. Power BI Star-Schema Model Setup

Import the 9 cleaned tables (`countries`, `customers`, `products`, `inventory`, `marketing`, `orders`, `order_items`, `payments`, `returns`) and configure **single-direction (1 → Many)** relationships:

| From (1 Side) | To (Many Side) | Key | Cardinality |
|---|---|---|---|
| `countries` | `customers` | `country_code` | 1 : * |
| `countries` | `orders` | `country_code` | 1 : * |
| `countries` | `marketing` | `target_country_code` | 1 : * (Inactive — use `USERELATIONSHIP` when needed) |
| `customers` | `orders` | `customer_id` | 1 : * |
| `products` | `order_items` | `product_id` | 1 : * |
| `products` | `inventory` | `product_id` | 1 : * |
| `orders` | `order_items` | `order_id` | 1 : * |
| `orders` | `payments` | `order_id` | 1 : 1 |
| `orders` | `returns` | `order_id` | 1 : * |
| `marketing` | `orders` | `campaign_id` | 1 : * |
| `DateTable` | `orders` | `Date` → `order_date` | 1 : * |

### DAX Calendar Table
```dax
DateTable =
ADDCOLUMNS(
    CALENDAR(DATE(2024, 1, 1), DATE(2025, 12, 31)),
    "Year", YEAR([Date]),
    "Quarter", "Q" & QUARTER([Date]),
    "MonthNum", MONTH([Date]),
    "MonthName", FORMAT([Date], "MMM"),
    "YearMonth", FORMAT([Date], "YYYY-MM"),
    "Weekday", FORMAT([Date], "ddd"),
    "IsWeekend", IF(WEEKDAY([Date], 2) >= 6, "Weekend", "Weekday")
)
```
Mark `DateTable` as Date Table and sort `MonthName` by `MonthNum`.

---

## 2. Production DAX Measures Library

```dax
// --- Core Revenue & Volume ---
Total Orders =
DISTINCTCOUNT(orders[order_id])

Valid Orders =
CALCULATE([Total Orders], orders[order_status] <> "Cancelled")

Gross Merch Revenue =
CALCULATE(SUM(orders[gross_subtotal_usd]), orders[order_status] <> "Cancelled")

Net Merch Revenue =
CALCULATE(SUM(orders[net_subtotal_usd]), orders[order_status] <> "Cancelled")

Net Cash Collected =
SUM(payments[net_collected_usd])

Gross Profit =
CALCULATE(SUM(orders[gross_profit_usd]), orders[order_status] <> "Cancelled")

Gross Margin % =
DIVIDE([Gross Profit], [Net Merch Revenue], 0)

Average Order Value (AOV) =
DIVIDE(
    CALCULATE(SUM(orders[order_total_usd]), orders[order_status] <> "Cancelled"),
    [Valid Orders],
    0
)

// --- Time Intelligence ---
Net Revenue PY =
CALCULATE([Net Merch Revenue], SAMEPERIODLASTYEAR(DateTable[Date]))

Net Revenue YoY % =
DIVIDE([Net Merch Revenue] - [Net Revenue PY], [Net Revenue PY], 0)

// --- Returns & Cancellations ---
Cancel Rate % =
DIVIDE(
    CALCULATE([Total Orders], orders[order_status] = "Cancelled"),
    [Total Orders],
    0
)

Line Item Return Rate % =
DIVIDE(
    CALCULATE(COUNTROWS(order_items), order_items[is_returned] = "Yes"),
    CALCULATE(COUNTROWS(order_items), orders[order_status] <> "Cancelled"),
    0
)

Product Refunds USD =
SUM(returns[refund_amount_usd])

// --- Marketing & Inventory ---
Total Ad Spend =
SUM(marketing[spend_usd])

Blended ROAS =
DIVIDE(SUM(marketing[attributed_revenue_usd]), [Total Ad Spend], 0)

Inventory Value USD =
SUM(inventory[inventory_value_usd])

Low or Out of Stock Rows =
CALCULATE(
    COUNTROWS(inventory),
    inventory[stock_status] IN {"Low Stock", "Out of Stock"}
)
```

---

## 3. Recommended 4-Page Power BI Dashboard Layout

1. **Executive Overview:** KPI cards (`Net Merch Revenue`, `YoY %`, `Gross Margin %`, `AOV`, `Net Cash Collected`, `Return Rate %`), Monthly Revenue Trend (2024 vs 2025), Order Status Donut, Regional Map.
2. **Product & Returns Deep Dive:** Category Revenue vs Margin scatter plot, Return Rate % by Category bar chart, Top Returned SKUs table, Return Reason breakdown.
3. **Customers & Marketing:** RFM Segment LTV treemap, Acquisition Channel mix, Marketing Channel ROAS vs CPA combo chart, Campaign drill-through table.
4. **Operations & Inventory:** Warehouse stock-status matrix (`WH-NA`, `WH-EU`, `WH-APAC`), Reorder Alert table filtered to `Low Stock` / `Out of Stock`, Payment Method effective fee rate comparison.

---

## 4. Useful Excel 365 Formulas (`GlobalShop_Online_Cleaned.xlsx`)

Since every sheet is formatted as an Excel Table (`tbl_Orders`, `tbl_Customers`, `tbl_Products`, `tbl_Payments`):

```excel
// Lookup product category from Order_Items row
=XLOOKUP([@product_id], tbl_Products[product_id], tbl_Products[category], "Unknown")

// Lookup customer segment onto Orders
=XLOOKUP([@customer_id], tbl_Customers[customer_id], tbl_Customers[customer_segment], "Unknown")

// Net Merch Revenue for a specific year (excl. Cancelled)
=SUMIFS(tbl_Orders[net_subtotal_usd], tbl_Orders[order_status], "<>Cancelled", tbl_Orders[order_date], ">=2025-01-01", tbl_Orders[order_date], "<=2025-12-31")

// Dynamic top 10 orders by value
=TAKE(SORT(FILTER(tbl_Orders, tbl_Orders[order_status]<>"Cancelled"), 20, -1), 10)
```

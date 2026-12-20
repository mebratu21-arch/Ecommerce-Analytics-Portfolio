# End-to-End E-Commerce Analytics — UCI Online Retail II

> **Honesty / Ground-Truth Notice:** The real **UCI Online Retail II** file (`online_retail_II.xlsx`) was **not present** in this workspace when the project was built. Therefore, **no UCI Online Retail II numbers are fabricated**.
> - Real UCI run outputs write to: `outputs_uci/` (once you place the file in `data/raw/`).
> - Pipeline verification smoke test ran on our local synthetic **GlobalShop Online** dataset mapped to the exact UCI column schema, isolated cleanly inside `outputs_smoke_test_globalshop/`.

---

## How to Run on the Real UCI Online Retail II Dataset
1. Download **Online Retail II** from the official UCI repository: `https://archive.ics.uci.edu/dataset/502/online+retail+ii`
2. Save `online_retail_II.xlsx` (or `online_retail_II.csv`) into `data/raw/`.
3. Run the complete Phase 1–6 pipeline:
   ```bash
   python online_retail_ii_pipeline.py
   ```
4. Or step through the teaching notebook cell by cell:
   - [online_retail_ii_analysis.ipynb](online_retail_ii_analysis.ipynb)

*(Environment note: tested locally on Python 3.14; fully compatible with Python 3.12.)*

---

## Excel-to-Python Quick Translation Guide

| Task | Excel Equivalent | Python / Pandas |
|---|---|---|
| Open workbook & stack tabs | Copy-paste two sheets | `pd.concat(pd.read_excel(..., sheet_name=None).values())` |
| Check blanks per column | `=COUNTBLANK(range)` | `df.isna().sum()` |
| Remove duplicates | *Data → Remove Duplicates* | `df.drop_duplicates()` |
| Flag cancelled invoices | `=LEFT(A2,1)="C"` | `df['invoice'].str.startswith('C')` |
| Fix text dates | *Text to Columns → Date* | `pd.to_datetime(df['invoice_date'])` |
| Calculate Revenue | `=D2 * F2` | `df['revenue'] = df['quantity'] * df['unit_price']` |
| PivotTable summary | Insert → PivotTable | `df.groupby(...).agg(...)` |
| Count unique orders | Distinct Count in Pivot | `invoice=('invoice', 'nunique')` |
| Quintile RFM buckets | `PERCENTILE.INC` + nested `IF` | `pd.qcut(series, 5, labels=[...])` |
| 2D Retention matrix | PivotTable % of Row Total | `unstack()` + `.divide(cohort_sizes, axis=0)` |
| Automated segmentation | Manual multi-rule `IF()` | `KMeans` + `StandardScaler` + `np.log1p` |

---

## Key Analytical Assumptions & Validation Rules
1. **Missing `Customer ID`:** Kept in `cleaned_transactions_all.csv` so total company revenue, monthly trends, products, and countries are NOT understated; excluded **only** from customer-level RFM, cohort retention, and K-Means clustering (`cleaned_transactions_known_customers.csv`).
2. **Cancelled Invoices & Negative Quantities:** Separated into `cancelled_returns_audit.csv` instead of silently dropped, preserving return-rate auditability.
3. **Invalid Prices & Non-Product Codes:** Rows with `UnitPrice <= 0`, `Quantity <= 0`, or adjustment codes (`POST`, `D`, `M`, `DOT`, `CRUK`, `BANK CHARGES`, `ADJUST`, `TEST`, `C2`, `B`, `PADS`) are excluded from merchandise revenue.
4. **Revenue & AOV Integrity:** `Revenue = Quantity × UnitPrice`, and `AOV = Total Revenue / Unique Invoices` (never divided by row count).
5. **K-Means Preprocessing:** `np.log1p` + `StandardScaler` prevents extreme wholesale buyers from skewing Euclidean distances; `k` is chosen automatically by **Silhouette Score** alongside the Elbow curve.
6. **Hard Validation Assertions:** The pipeline fails fast if any cleaned row has `quantity <= 0`, `unit_price <= 0`, `revenue <= 0`, or invalid `invoice_date`.

## Exports Generated (Ready for MySQL 9.3 & Power BI)
- `cleaned_transactions_all.csv`
- `cleaned_transactions_known_customers.csv`
- `cancelled_returns_audit.csv`
- `monthly_revenue.csv`
- `product_performance.csv`
- `customer_purchasing_patterns.csv`
- `hourly_purchasing_pattern.csv`
- `country_performance.csv`
- `customer_rfm_clusters.csv`
- `kmeans_cluster_profiles.csv`
- `rfm_segment_summary.csv`
- `cohort_retention_pct.csv`
- `product_basket_pairs.csv`
- `sales_forecast_6m.csv`
- 8 polished business PNG charts inside `charts/`
- Data-driven `ANALYSIS_REPORT.md` (with chart interpretations, assumptions & recommendations)

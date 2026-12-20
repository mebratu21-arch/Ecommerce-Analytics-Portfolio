# End-to-End Online Retail II Analytics Report

> **Source Used:** `SMOKE TEST ONLY — Local Synthetic GlobalShop Online (NOT UCI Online Retail II)`
> **Honesty Note:** Every metric below was computed live by `online_retail_ii_pipeline.py` with zero fabricated numbers.

## 1. Data Cleaning Audit
- Raw rows loaded: **50,684**
- Exact duplicates found & removed: **0**
- Missing `Customer ID` in raw: **0** (retained in `cleaned_transactions_all.csv` for accurate totals; excluded only from customer-level RFM/Cohorts/K-Means)
- Cancelled invoices / negative qty separated to audit table: **6,210**
- Invalid prices / zero qty removed: **0**
- Non-product adjustment codes removed: **0**
- Final clean valid sales rows (all): **44,474**
- Final clean valid sales rows (known customers): **44,474**
- Anonymous guest revenue preserved in total: **`$0.00`**

## 2. Core Business KPIs
- **Total Valid Revenue:** `$6,787,018.06`
- **Unique Invoices:** `18,407`
- **Average Order Value (AOV):** `$368.72`
- **Known Active Customers:** `3,909` (**75.7% repeat rate**)
- **Peak Month:** `2025-11` (`$565,408.93`, 1,427 invoices)
- **Slowest Month:** `2024-02` (`$171,880.82`, 500 invoices)
- **Peak Hour of Day:** `19:00` (`$502,083.75`)
- **Best K-Means Cluster Count:** `k = 2` (Silhouette = `0.373`)
- **Sales Forecast Holdout Accuracy:** MAPE = `6.00%` (MAE = `$28,607.36`)

## 3. Top 5 Countries
```text
       country  invoices  customers    revenue  revenue_share_pct
 United States      4617        958 1702507.11              25.08
United Kingdom      1961        396  744296.56              10.97
       Germany      1335        297  504550.71               7.43
        Canada      1310        284  486837.26               7.17
     Australia      1054        223  377672.37               5.56
```

## 4. RFM Segment Summary
```text
       rfm_segment  customers  total_rev  avg_freq
         Champions        710 2978061.90     11.12
   Loyal Customers        924 1668875.50      5.20
At-Risk High Value        417 1109990.60      5.67
   Needs Attention       1419  799216.08      1.91
Recent / Promising        439  230873.98      1.43
```

## 5. K-Means Cluster Profiles
```text
 kmeans_cluster  customers  avg_recency_d  avg_frequency  avg_monetary  total_revenue
              0       2068         200.17           1.86        606.44     1254125.65
              1       1841          68.73           7.91       3005.37     5532892.41
```

## 6. Top 5 Product Basket Pairs (Cross-Sell Candidates)
```text
                           product_a                           product_b  co_occurrences  confidence_a_to_b_pct  lift
CraftNest Handwoven Pantry Canisters     FlexForm Heavy-Duty Foam Roller              13                   5.35  1.25
    AcousticPro Precision Microphone       WarmGlow Insulated Floor Lamp              19                   9.41  1.07
         BrightNest Pro Wi-Fi Camera TrailPeak Adjustable Travel Tumbler              15                   4.66  1.02
      LumaTech Compact Braided Cable PieceCraft Creative 3D Globe Puzzle              10                   4.85  1.02
    NordCoast Waterproof Puffer Vest       LumaHome Artisan Dimmer Torch              10                   2.00  0.92
```

## 7. Next 6-Month Sales Forecast (Deseasonalized Trend × Seasonal Index)
```text
year_month  forecast_revenue
   2026-01         258020.38
   2026-02         238858.55
   2026-03         283111.47
   2026-04         332002.45
   2026-05         345274.91
   2026-06         313346.80
```

## 8. Chart Guide & Interpretations (`charts/`)
1. `01_monthly_revenue_trend.png` — Dual-panel revenue trend + AOV bars showing seasonality vs. basket size stability.
2. `02_top_products_and_countries.png` — Hero SKU and geographic concentration (with `$K` callouts).
3. `03_seasonality_heatmap_dow_month.png` — Identifies high-demand weekdays × calendar months for staffing & ad scheduling.
4. `04_cohort_retention_heatmap.png` — Tracks % of each acquisition cohort returning in subsequent months.
5. `05_kmeans_elbow_and_clusters.png` — Elbow curve (`k=2..6`) and log-scaled Recency vs. Monetary cluster separation.
6. `06_sales_forecast.png` — Seamless actual-to-forecast projection using 2-pass deseasonalized trend regression.
7. `07_customer_purchasing_patterns.png` — Order-frequency skew (one-time vs. repeat buyers) and peak hour-of-day demand.
8. `08_rfm_segments_and_basket.png` — Revenue contribution by RFM segment and top association-lift cross-sell pairs.

## 9. Assumptions & Methodology Notes
- **Revenue Definition:** `Revenue = Quantity × UnitPrice` on positive-price, positive-quantity, non-cancelled product rows.
- **Invoice vs. Customer Grain:** AOV divides by unique `invoice`, never row count.
- **Missing Customer IDs:** Excluded only from customer-centric models (RFM, Cohorts, K-Means), not total revenue.
- **Forecast Limitation:** A 24-month seasonal trend baseline captures macro seasonality and growth, not exogenous macro shocks, stockouts, or unannounced promotions.

## 10. Key Business Recommendations
1. Protect top-revenue & high-value cluster customers with priority loyalty perks and early seasonal access.
2. Target `At-Risk High Value` customers with automated win-back campaigns before recency exceeds 270 days.
3. Leverage top high-lift basket pairs for cross-sell bundles at checkout.
4. Align inventory replenishment & paid-media budgets with seasonal heatmap peaks and the peak buying hour (`19:00`).

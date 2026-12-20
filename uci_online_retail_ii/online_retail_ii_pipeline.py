"""
End-to-End E-Commerce Analytics Pipeline — UCI Online Retail II
===============================================================
Covers Phases 1–6:
  Phase 1: Data Loading & Schema Inspection
  Phase 2: Auditable Data Cleaning (Missing CustomerID, Duplicates, Cancellations,
           Negative Qty, Invalid Prices, Non-Product Codes, Dates, Revenue)
  Phase 3: Exploratory Data Analysis (Monthly, Product, Customer, Country, AOV, Seasonality)
  Phase 4: Advanced Analytics (RFM, Cohort Retention, Basket Analysis, Forecasting, K-Means)
  Phase 5: Business Visualizations (6 polished PNG charts)
  Phase 6: SQL & Power BI Exports + Data-Driven Markdown Report

HONESTY GUARANTEE:
  - Does NOT fabricate any UCI Online Retail II results.
  - Real UCI mode expects `data/raw/online_retail_II.xlsx` (or `.csv`).
  - Optional `--demo-local` mode runs a smoke test using the local synthetic
    GlobalShop Online dataset mapped to the exact UCI column schema, saving to
    `outputs_smoke_test_globalshop/` so test outputs never masquerade as UCI results.
"""

from __future__ import annotations

import argparse
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent
RAW_UCI_DIR = BASE_DIR / "data" / "raw"
GLOBALSHOP_CLEAN = BASE_DIR.parent / "Ecommerce-Analytics-Portfolio" / "01_Dataset" / "cleaned"

NON_PRODUCT_CODES = {"POST", "D", "M", "DOT", "CRUK", "BANK CHARGES", "ADJUST", "ADJUST2", "TEST", "C2", "B", "PADS"}

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["text.parse_math"] = False
NAVY = "#1B365D"
TEAL = "#0F766E"
AMBER = "#D97706"
BLUE = "#2E6B9E"
PURPLE = "#7C3AED"


# ---------------------------------------------------------------------------
# PHASE 1: DATA LOADING
# ---------------------------------------------------------------------------
def load_real_uci() -> tuple[pd.DataFrame, str]:
    xlsx_path = RAW_UCI_DIR / "online_retail_II.xlsx"
    csv_path = RAW_UCI_DIR / "online_retail_II.csv"
    if xlsx_path.exists():
        print(f"[Phase 1] Loading Excel workbook: {xlsx_path}")
        sheets = pd.read_excel(xlsx_path, sheet_name=None, engine="openpyxl")
        print(f"  Sheets detected: {list(sheets.keys())}")
        df = pd.concat(sheets.values(), ignore_index=True)
        return df, f"UCI Online Retail II ({xlsx_path.name})"
    if csv_path.exists():
        print(f"[Phase 1] Loading CSV file: {csv_path}")
        df = pd.read_csv(csv_path, encoding_errors="replace")
        return df, f"UCI Online Retail II ({csv_path.name})"
    raise FileNotFoundError(
        "Real UCI Online Retail II file not found.\n"
        f"Download it from https://archive.ics.uci.edu/dataset/502/online+retail+ii and place it at:\n"
        f"  {xlsx_path}\n"
        f"  or {csv_path}\n"
        "To run a verified pipeline smoke test right now on the local synthetic GlobalShop dataset, pass --demo-local."
    )


def load_local_smoke_test() -> tuple[pd.DataFrame, str]:
    """Maps local synthetic GlobalShop Online tables into exact UCI Online Retail II schema."""
    print("[Phase 1] --demo-local enabled: mapping local SYNTHETIC GlobalShop Online to UCI schema.")
    orders = pd.read_csv(GLOBALSHOP_CLEAN / "orders.csv")
    items = pd.read_csv(GLOBALSHOP_CLEAN / "order_items.csv")
    products = pd.read_csv(GLOBALSHOP_CLEAN / "products.csv")[["product_id", "sku", "product_name"]]
    countries = pd.read_csv(GLOBALSHOP_CLEAN / "countries.csv")[["country_code", "country_name"]]

    merged = (
        items.merge(orders[["order_id", "customer_id", "order_timestamp", "order_status", "country_code"]], on="order_id")
        .merge(products, on="product_id")
        .merge(countries, on="country_code")
    )
    is_cancel = merged["order_status"].eq("Cancelled") | merged["is_returned"].eq("Yes")
    df = pd.DataFrame({
        "Invoice": np.where(is_cancel, "C" + merged["order_id"], merged["order_id"]),
        "StockCode": merged["sku"],
        "Description": merged["product_name"],
        "Quantity": np.where(is_cancel, -merged["quantity"], merged["quantity"]),
        "InvoiceDate": merged["order_timestamp"],
        "Price": merged["unit_price_usd"],
        "Customer ID": merged["customer_id"],
        "Country": merged["country_name"],
    })
    return df, "SMOKE TEST ONLY — Local Synthetic GlobalShop Online (NOT UCI Online Retail II)"


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    col_map = {
        "invoiceno": "invoice", "invoice": "invoice",
        "stockcode": "stock_code", "stock_code": "stock_code",
        "description": "description",
        "quantity": "quantity",
        "invoicedate": "invoice_date", "invoice_date": "invoice_date",
        "unitprice": "unit_price", "price": "unit_price", "unit_price": "unit_price",
        "customerid": "customer_id", "customer id": "customer_id", "customer_id": "customer_id",
        "country": "country",
    }
    renamed = {}
    for c in df.columns:
        key = str(c).strip().lower()
        if key in col_map:
            renamed[c] = col_map[key]
    df = df.rename(columns=renamed).copy()
    required = ["invoice", "stock_code", "description", "quantity", "invoice_date", "unit_price", "customer_id", "country"]
    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(f"Missing expected columns after normalization: {missing}")
    return df[required]


# ---------------------------------------------------------------------------
# PHASE 2: DATA CLEANING
# ---------------------------------------------------------------------------
def clean_data(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    print("\n[Phase 2] Running auditable data cleaning...")
    audit = {"raw_rows": int(len(raw))}

    df = raw.copy()
    # Convert types safely (like Excel 'Text to Columns' + number/date formatting)
    df["invoice"] = df["invoice"].astype(str).str.strip()
    df["stock_code"] = df["stock_code"].astype(str).str.strip().str.upper()
    df["description"] = df["description"].astype("string").str.strip()
    df["country"] = df["country"].astype(str).str.strip()
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")

    audit["missing_invoice_date"] = int(df["invoice_date"].isna().sum())
    audit["missing_customer_id_raw"] = int(df["customer_id"].isna().sum())
    audit["exact_duplicates"] = int(df.duplicated().sum())

    # Step 2a: Drop exact duplicate rows (Excel: Data -> Remove Duplicates)
    df = df.drop_duplicates().copy()

    # Step 2b: Drop unparseable dates
    df = df.dropna(subset=["invoice_date", "quantity", "unit_price"]).copy()

    # Step 2c: Separate cancelled invoices & negative quantities into audit table
    is_cancelled = df["invoice"].str.upper().str.startswith("C") | (df["quantity"] < 0)
    cancelled_df = df.loc[is_cancelled].copy()
    cancelled_df["revenue"] = (cancelled_df["quantity"] * cancelled_df["unit_price"]).round(2)
    audit["cancelled_or_neg_qty_rows"] = int(len(cancelled_df))
    df = df.loc[~is_cancelled].copy()

    # Step 2d: Filter invalid prices (<= 0) and zero quantities
    bad_price = (df["unit_price"] <= 0) | (df["quantity"] <= 0)
    audit["invalid_price_or_zero_qty_rows"] = int(bad_price.sum())
    df = df.loc[~bad_price].copy()

    # Step 2e: Exclude known non-product adjustment stock codes
    non_prod = df["stock_code"].isin(NON_PRODUCT_CODES)
    audit["non_product_code_rows"] = int(non_prod.sum())
    df = df.loc[~non_prod].copy()

    # Step 2f: Compute Revenue = Quantity * UnitPrice & calendar helper fields
    df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
    df["year_month"] = df["invoice_date"].dt.to_period("M").astype(str)
    df["month_num"] = df["invoice_date"].dt.month
    df["day_of_week"] = df["invoice_date"].dt.day_name()
    df["hour"] = df["invoice_date"].dt.hour
    df["description"] = df["description"].fillna("Unknown Product")

    # Keep TWO clean views:
    # 1) All valid sales (incl. anonymous guests) -> accurate total revenue & trends
    # 2) Known Customer ID only -> required for RFM, Cohorts, and K-Means
    sales_all = df.reset_index(drop=True)
    sales_known = sales_all.dropna(subset=["customer_id"]).copy()
    sales_known["customer_id"] = sales_known["customer_id"].astype(str).str.replace(r"\.0$", "", regex=True).str.strip()

    audit["clean_sales_all_rows"] = int(len(sales_all))
    audit["clean_sales_known_cust_rows"] = int(len(sales_known))
    audit["anonymous_sales_revenue"] = float(sales_all.loc[sales_all["customer_id"].isna(), "revenue"].sum())

    # Validation assertions (fail fast if any bad row leaks through!)
    assert (sales_all["quantity"] > 0).all(), "Positive quantity check failed!"
    assert (sales_all["unit_price"] > 0).all(), "Positive unit_price check failed!"
    assert (sales_all["revenue"] > 0).all(), "Positive revenue check failed!"
    assert (sales_all["invoice_date"].notna()).all(), "Valid date check failed!"
    print("  Audit:", audit)
    return sales_all, sales_known, cancelled_df, audit


# ---------------------------------------------------------------------------
# PHASE 3 & 4: EDA + ADVANCED ANALYTICS
# ---------------------------------------------------------------------------
def run_analytics(sales_all: pd.DataFrame, sales_known: pd.DataFrame, out_dir: Path, chart_dir: Path) -> dict:
    print("\n[Phase 3 & 4] Running EDA, RFM, Cohorts, Basket, Forecasting & K-Means...")
    results: dict = {}

    # 3A. Monthly Revenue Trend & AOV (Invoice grain, NOT row grain!)
    monthly = (
        sales_all.groupby("year_month", as_index=False)
        .agg(
            invoices=("invoice", "nunique"),
            customers=("customer_id", "nunique"),
            units=("quantity", "sum"),
            revenue=("revenue", "sum"),
        )
        .sort_values("year_month")
    )
    monthly["aov"] = (monthly["revenue"] / monthly["invoices"]).round(2)
    monthly["mom_growth_pct"] = (monthly["revenue"].pct_change() * 100).round(2)
    monthly.to_csv(out_dir / "monthly_revenue.csv", index=False)
    results["monthly"] = monthly

    # Overall AOV
    total_rev = float(sales_all["revenue"].sum())
    total_inv = int(sales_all["invoice"].nunique())
    results["overall_aov"] = total_rev / total_inv if total_inv else 0.0
    results["total_revenue"] = total_rev
    results["total_invoices"] = total_inv
    results["total_known_customers"] = int(sales_known["customer_id"].nunique())

    # 3B. Top Products
    top_prod = (
        sales_all.groupby(["stock_code", "description"], as_index=False)
        .agg(units=("quantity", "sum"), invoices=("invoice", "nunique"), revenue=("revenue", "sum"))
        .sort_values("revenue", ascending=False)
    )
    top_prod.to_csv(out_dir / "product_performance.csv", index=False)
    results["top_products"] = top_prod

    # 3D. Customer Purchasing Patterns (order frequency & hour-of-day buying)
    cust_orders = (
        sales_known.groupby("customer_id", as_index=False)
        .agg(
            orders=("invoice", "nunique"),
            units=("quantity", "sum"),
            revenue=("revenue", "sum"),
            first_order=("invoice_date", "min"),
            last_order=("invoice_date", "max"),
        )
    )
    cust_orders["tenure_days"] = (cust_orders["last_order"] - cust_orders["first_order"]).dt.days
    cust_orders["is_repeat"] = cust_orders["orders"] >= 2
    cust_orders.to_csv(out_dir / "customer_purchasing_patterns.csv", index=False)
    results["cust_patterns"] = cust_orders

    hourly_buying = (
        sales_all.groupby("hour", as_index=False)
        .agg(invoices=("invoice", "nunique"), revenue=("revenue", "sum"))
        .sort_values("hour")
    )
    hourly_buying.to_csv(out_dir / "hourly_purchasing_pattern.csv", index=False)
    results["hourly"] = hourly_buying

    # 3E. Country Performance
    country_perf = (
        sales_all.groupby("country", as_index=False)
        .agg(invoices=("invoice", "nunique"), customers=("customer_id", "nunique"), revenue=("revenue", "sum"))
        .sort_values("revenue", ascending=False)
    )
    country_perf["revenue_share_pct"] = (country_perf["revenue"] / total_rev * 100).round(2)
    country_perf.to_csv(out_dir / "country_performance.csv", index=False)
    results["country_perf"] = country_perf

    # 4A. RFM Segmentation (Known customers only!)
    snapshot = sales_known["invoice_date"].max() + pd.Timedelta(days=1)
    rfm = (
        sales_known.groupby("customer_id", as_index=False)
        .agg(
            recency_days=("invoice_date", lambda s: int((snapshot - s.max()).days)),
            frequency=("invoice", "nunique"),
            monetary=("revenue", "sum"),
        )
    )
    rfm["R"] = pd.qcut(rfm["recency_days"], 5, labels=[5, 4, 3, 2, 1], duplicates="drop").astype(int)
    rfm["F"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M"] = pd.qcut(rfm["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["rfm_score"] = rfm["R"].astype(str) + rfm["F"].astype(str) + rfm["M"].astype(str)

    def map_seg(row: pd.Series) -> str:
        if row["R"] >= 4 and row["F"] >= 4 and row["M"] >= 4:
            return "Champions"
        if row["R"] >= 3 and row["F"] >= 3:
            return "Loyal Customers"
        if row["R"] >= 4 and row["F"] <= 2:
            return "Recent / Promising"
        if row["R"] <= 2 and row["M"] >= 4:
            return "At-Risk High Value"
        return "Needs Attention"

    rfm["rfm_segment"] = rfm.apply(map_seg, axis=1)

    # 4B. K-Means Customer Clustering (log1p + StandardScaler)
    X_raw = rfm[["recency_days", "frequency", "monetary"]].clip(lower=0)
    X_log = np.log1p(X_raw)
    X_scaled = StandardScaler().fit_transform(X_log)

    ks = list(range(2, 7))
    inertias, sils = [], []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=10, random_state=42)
        labels = km.fit_predict(X_scaled)
        inertias.append(float(km.inertia_))
        sils.append(float(silhouette_score(X_scaled, labels)))
    best_k = ks[int(np.argmax(sils))]
    km_best = KMeans(n_clusters=best_k, n_init=10, random_state=42)
    rfm["kmeans_cluster"] = km_best.fit_predict(X_scaled)
    rfm.to_csv(out_dir / "customer_rfm_clusters.csv", index=False)
    results["rfm"] = rfm
    results["best_k"] = best_k
    results["best_silhouette"] = float(max(sils))

    cluster_profile = (
        rfm.groupby("kmeans_cluster", as_index=False)
        .agg(
            customers=("customer_id", "count"),
            avg_recency_d=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
            total_revenue=("monetary", "sum"),
        )
        .round(2)
    )
    cluster_profile.to_csv(out_dir / "kmeans_cluster_profiles.csv", index=False)
    results["cluster_profile"] = cluster_profile

    # 4C. Customer Retention Cohort Analysis (monthly cohorts)
    ck = sales_known[["customer_id", "invoice_date"]].copy()
    ck["order_month"] = ck["invoice_date"].dt.to_period("M")
    ck["cohort_month"] = ck.groupby("customer_id")["order_month"].transform("min")
    ck["cohort_index"] = (ck["order_month"].dt.year - ck["cohort_month"].dt.year) * 12 + (
        ck["order_month"].dt.month - ck["cohort_month"].dt.month
    )
    cohort_counts = ck.groupby(["cohort_month", "cohort_index"])["customer_id"].nunique().unstack(fill_value=0)
    cohort_sizes = cohort_counts.iloc[:, 0]
    retention = cohort_counts.divide(cohort_sizes, axis=0) * 100
    retention.index = retention.index.astype(str)
    retention.round(1).to_csv(out_dir / "cohort_retention_pct.csv")
    results["retention"] = retention

    # 4D. Product Basket Analysis (pair co-occurrence: Support, Confidence, Lift)
    # Limit to top 60 most frequent SKUs for clean, fast basket pairs
    top_skus = set(sales_all["stock_code"].value_counts().head(60).index)
    baskets = (
        sales_all[sales_all["stock_code"].isin(top_skus)]
        .groupby("invoice")["stock_code"]
        .apply(lambda s: sorted(set(s)))
    )
    n_baskets = len(baskets)
    item_freq: dict[str, int] = {}
    pair_freq: dict[tuple[str, str], int] = {}
    for items_list in baskets:
        for it in items_list:
            item_freq[it] = item_freq.get(it, 0) + 1
        if len(items_list) >= 2:
            for a, b in combinations(items_list, 2):
                pair_freq[(a, b)] = pair_freq.get((a, b), 0) + 1

    sku_name = sales_all.groupby("stock_code")["description"].agg(lambda s: s.mode().iloc[0]).to_dict()
    pair_rows = []
    for (a, b), cnt in pair_freq.items():
        if cnt < 10:
            continue
        supp_ab = cnt / n_baskets
        supp_a = item_freq[a] / n_baskets
        supp_b = item_freq[b] / n_baskets
        conf_ab = supp_ab / supp_a
        lift = supp_ab / (supp_a * supp_b)
        pair_rows.append({
            "sku_a": a, "product_a": sku_name.get(a, a),
            "sku_b": b, "product_b": sku_name.get(b, b),
            "co_occurrences": cnt,
            "support_pct": round(supp_ab * 100, 3),
            "confidence_a_to_b_pct": round(conf_ab * 100, 2),
            "lift": round(lift, 2),
        })
    basket_df = pd.DataFrame(pair_rows).sort_values(["lift", "co_occurrences"], ascending=False) if pair_rows else pd.DataFrame()
    basket_df.to_csv(out_dir / "product_basket_pairs.csv", index=False)
    results["basket"] = basket_df

    # 4E. Sales Forecasting (2-pass deseasonalized trend + seasonal index, 3-month holdout)
    # Fitting a linear trend directly on raw Q4-spiked series exaggerates slope.
    # Instead: estimate initial seasonal indices relative to monthly-mean, deseasonalize,
    # fit trend on the deseasonalized series, then reapply normalized seasonal factors.
    def fit_deseasonalized_forecast(train_df: pd.DataFrame, future_df: pd.DataFrame) -> np.ndarray:
        avg_lvl = float(train_df["revenue"].mean())
        raw_sidx = train_df.groupby("m")["revenue"].mean() / max(avg_lvl, 1.0)
        # Normalize seasonal factors to average 1.0 across observed months
        sidx_map = (raw_sidx / raw_sidx.mean()).to_dict()
        deseas = train_df["revenue"] / train_df["m"].map(sidx_map).fillna(1.0)
        sl, ic = np.polyfit(train_df["t"], deseas, 1)
        # Refine seasonal indices using detrended actuals (1 pass)
        trend_tr = np.maximum(ic + sl * train_df["t"], 1.0)
        ref_raw = (train_df["revenue"] / trend_tr).groupby(train_df["m"]).mean()
        ref_map = (ref_raw / ref_raw.mean()).to_dict()
        deseas2 = train_df["revenue"] / train_df["m"].map(ref_map).fillna(1.0)
        sl2, ic2 = np.polyfit(train_df["t"], deseas2, 1)
        return np.maximum(ic2 + sl2 * future_df["t"], 0.0) * future_df["m"].map(ref_map).fillna(1.0)

    ms = monthly[["year_month", "revenue"]].copy()
    ms["date"] = pd.to_datetime(ms["year_month"] + "-01")
    ms["t"] = np.arange(len(ms))
    ms["m"] = ms["date"].dt.month
    if len(ms) >= 12:
        hold = 3
        tr, te = ms.iloc[:-hold].copy(), ms.iloc[-hold:].copy()
        te["pred"] = fit_deseasonalized_forecast(tr, te)
        mae = float(np.mean(np.abs(te["revenue"] - te["pred"])))
        mape = float(np.mean(np.abs((te["revenue"] - te["pred"]) / te["revenue"])) * 100)

        fut_dates = pd.date_range(ms["date"].max() + pd.offsets.MonthBegin(1), periods=6, freq="MS")
        fut = pd.DataFrame({
            "date": fut_dates,
            "t": np.arange(len(ms), len(ms) + 6),
        })
        fut["m"] = fut["date"].dt.month
        fut["forecast_revenue"] = fit_deseasonalized_forecast(ms, fut).round(2)
        fut["year_month"] = fut["date"].dt.strftime("%Y-%m")
        fut[["year_month", "forecast_revenue"]].to_csv(out_dir / "sales_forecast_6m.csv", index=False)
        results["forecast"] = fut
        results["forecast_mae"] = mae
        results["forecast_mape"] = mape
    else:
        results["forecast"] = pd.DataFrame()
        results["forecast_mae"] = None
        results["forecast_mape"] = None

    # -----------------------------------------------------------------------
    # PHASE 5: VISUALIZATIONS (8 Polished Executive Business Charts)
    # -----------------------------------------------------------------------
    print("[Phase 5] Rendering 8 polished business charts...")

    # Chart 1: Monthly Revenue Trend & AOV (2-panel)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.2), dpi=160, sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    ax1.plot(monthly["year_month"], monthly["revenue"] / 1000, marker="o", linewidth=2.2, color=NAVY, label="Revenue ($K)")
    ax1.fill_between(monthly["year_month"], monthly["revenue"] / 1000, alpha=0.10, color=BLUE)
    peak_idx = int(monthly["revenue"].idxmax())
    peak_x = monthly.loc[peak_idx, "year_month"]
    peak_y = monthly.loc[peak_idx, "revenue"] / 1000
    ax1.annotate(
        f"Peak: {peak_x}\n${peak_y:,.0f}K",
        xy=(peak_idx, peak_y),
        xytext=(max(peak_idx - 5, 0), peak_y * 0.94),
        arrowprops={"arrowstyle": "->", "color": AMBER, "lw": 1.3},
        fontsize=8.5, fontweight="bold", color=NAVY,
        bbox={"boxstyle": "round,pad=0.3", "fc": "#FFFBEB", "ec": AMBER},
    )
    ax1.set_title("Monthly Valid Sales Revenue (USD Thousands) & Average Order Value", fontsize=12.5, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Revenue ($K)")
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.bar(monthly["year_month"], monthly["aov"], color=TEAL, alpha=0.85, width=0.65)
    ax2.axhline(results["overall_aov"], color=AMBER, linestyle="--", linewidth=1.3, label=f"Overall AOV: ${results['overall_aov']:,.2f}")
    ax2.set_ylim(0, float(monthly["aov"].max()) * 1.30)
    ax2.set_ylabel("AOV (USD)")
    ax2.tick_params(axis="x", rotation=45, labelsize=8)
    ax2.legend(fontsize=8, loc="upper left", frameon=True)
    ax2.grid(axis="y", linestyle="--", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(chart_dir / "01_monthly_revenue_trend.png", dpi=160)
    plt.close(fig)

    # Chart 2: Top 10 Products & Top 10 Countries (smart ellipsis + value labels)
    def shorten(text: str, n: int = 34) -> str:
        t = str(text)
        return t if len(t) <= n else t[: n - 1].rstrip() + "…"

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), dpi=160)
    tp = top_prod.head(10).sort_values("revenue", ascending=True)
    bars1 = ax1.barh([shorten(s, 34) for s in tp["description"]], tp["revenue"] / 1000, color=BLUE)
    ax1.bar_label(bars1, fmt="$%.0fK", padding=4, fontsize=8, color=NAVY)
    ax1.set_title("Top 10 Products by Revenue ($K)", fontweight="bold", color=NAVY)
    ax1.set_xlabel("Valid Revenue ($ Thousands)")
    ax1.set_xlim(0, float(tp["revenue"].max() / 1000) * 1.22)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    tc = country_perf.head(10).sort_values("revenue", ascending=True)
    bars2 = ax2.barh(tc["country"], tc["revenue"] / 1000, color=TEAL)
    ax2.bar_label(bars2, fmt="$%.0fK", padding=4, fontsize=8, color=NAVY)
    ax2.set_title("Top 10 Countries by Revenue ($K)", fontweight="bold", color=NAVY)
    ax2.set_xlabel("Valid Revenue ($ Thousands)")
    ax2.set_xlim(0, float(tc["revenue"].max() / 1000) * 1.22)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(chart_dir / "02_top_products_and_countries.png", dpi=160)
    plt.close(fig)

    # Chart 3: Seasonality Heatmap (Day of Week x Month Names)
    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    month_abbr = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
                  7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"}
    piv = sales_all.pivot_table(index="day_of_week", columns="month_num", values="revenue", aggfunc="sum", fill_value=0)
    piv = piv.reindex([d for d in dow_order if d in piv.index]) / 1000
    piv.columns = [month_abbr.get(c, str(c)) for c in piv.columns]
    fig, ax = plt.subplots(figsize=(10.8, 4.3), dpi=160)
    sns.heatmap(piv, cmap="YlGnBu", annot=False, ax=ax, cbar_kws={"label": "Revenue ($K)"})
    ax.set_title("Seasonal Revenue Heatmap: Day of Week × Month ($K)", fontweight="bold", color=NAVY)
    ax.set_xlabel("Calendar Month")
    ax.set_ylabel("")
    plt.tight_layout()
    plt.savefig(chart_dir / "03_seasonality_heatmap_dow_month.png", dpi=160)
    plt.close(fig)

    # Chart 4: Cohort Retention Heatmap (first 12 cohorts x 12 months)
    ret_sub = retention.iloc[:12, :12]
    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=160)
    sns.heatmap(ret_sub, annot=True, fmt=".0f", cmap="Blues", vmin=0, vmax=60, ax=ax, cbar_kws={"label": "Retention %"})
    ax.set_title("Monthly Customer Cohort Retention (%)", fontweight="bold", color=NAVY)
    ax.set_xlabel("Months Since First Purchase")
    ax.set_ylabel("Acquisition Cohort")
    plt.tight_layout()
    plt.savefig(chart_dir / "04_cohort_retention_heatmap.png", dpi=160)
    plt.close(fig)

    # Chart 5: K-Means Elbow (integer ticks) + Discrete Cluster Legend Scatter
    cluster_palette = [NAVY, TEAL, AMBER, PURPLE, "#DC2626", "#64748B"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.7), dpi=160)
    ax1.plot(ks, inertias, marker="o", color=NAVY, linewidth=2.2)
    ax1.axvline(best_k, color=AMBER, linestyle="--", linewidth=1.3, label=f"Best Silhouette k={best_k}")
    ax1.set_xticks(ks)
    ax1.set_title("K-Means Elbow Curve (Inertia)", fontweight="bold", color=NAVY)
    ax1.set_xlabel("Number of Clusters (k)")
    ax1.set_ylabel("Within-Cluster Inertia")
    ax1.legend(fontsize=8.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for cl_id in sorted(rfm["kmeans_cluster"].unique()):
        sub = rfm[rfm["kmeans_cluster"] == cl_id]
        ax2.scatter(
            sub["recency_days"], sub["monetary"],
            color=cluster_palette[int(cl_id) % len(cluster_palette)],
            alpha=0.52, s=16,
            label=f"Cluster {cl_id} (n={len(sub):,}, avg ${sub['monetary'].mean():,.0f})",
        )
    ax2.set_title(f"Customer Clusters (k={best_k}, Silhouette={max(sils):.2f})", fontweight="bold", color=NAVY)
    ax2.set_xlabel("Recency (days since last order)")
    ax2.set_ylabel("Monetary Spend ($, log scale)")
    ax2.set_yscale("log")
    ax2.legend(fontsize=8, loc="lower left", frameon=True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(chart_dir / "05_kmeans_elbow_and_clusters.png", dpi=160)
    plt.close(fig)

    # Chart 6: Deseasonalized Trend + Seasonal Forecast (seamlessly connected!)
    if not results["forecast"].empty:
        fig, ax = plt.subplots(figsize=(10.5, 4.5), dpi=160)
        ax.plot(ms["date"], ms["revenue"] / 1000, marker="o", linewidth=2.2, color=NAVY, label="Actual Monthly Revenue")
        fc_dates = [ms["date"].iloc[-1]] + list(results["forecast"]["date"])
        fc_vals = [ms["revenue"].iloc[-1] / 1000] + list(results["forecast"]["forecast_revenue"] / 1000)
        ax.plot(fc_dates, fc_vals, marker="s", linestyle="--", linewidth=2.0, color=AMBER, label="6-Month Forecast (Deseasonalized Trend)")
        ax.set_title(f"Monthly Sales Forecast — Next 6 Months (Holdout MAPE: {results['forecast_mape']:.1f}%)", fontweight="bold", color=NAVY)
        ax.set_ylabel("Revenue ($ Thousands)")
        ax.grid(axis="y", linestyle="--", alpha=0.45)
        ax.legend(fontsize=8.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        plt.savefig(chart_dir / "06_sales_forecast.png", dpi=160)
        plt.close(fig)

    # Chart 7: Customer Purchasing Patterns (Order Frequency + Hour of Day)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6), dpi=160)
    freq_cap = cust_orders["orders"].clip(upper=12).value_counts().sort_index()
    labels_f = [f"{int(k)}+" if k == 12 else str(int(k)) for k in freq_cap.index]
    bars_f = ax1.bar(labels_f, freq_cap.values, color=BLUE)
    ax1.bar_label(bars_f, padding=2, fontsize=7.5, color=NAVY)
    repeat_rate = float(cust_orders["is_repeat"].mean() * 100)
    ax1.set_title(f"Orders per Customer (Repeat Rate: {repeat_rate:.1f}%)", fontweight="bold", color=NAVY)
    ax1.set_xlabel("Completed Orders per Known Customer")
    ax1.set_ylabel("Number of Customers")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.bar(hourly_buying["hour"], hourly_buying["revenue"] / 1000, color=PURPLE, alpha=0.85)
    ax2.set_xticks(range(0, 24, 2))
    ax2.set_title("Valid Revenue by Hour of Day ($K)", fontweight="bold", color=NAVY)
    ax2.set_xlabel("Hour of Day (0–23)")
    ax2.set_ylabel("Revenue ($ Thousands)")
    ax2.grid(axis="y", linestyle="--", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(chart_dir / "07_customer_purchasing_patterns.png", dpi=160)
    plt.close(fig)

    # Chart 8: RFM Segment Revenue + Top Basket Pairs (Lift)
    rfm_seg_plot = (
        rfm.groupby("rfm_segment", as_index=False)
        .agg(customers=("customer_id", "count"), revenue=("monetary", "sum"))
        .sort_values("revenue", ascending=True)
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8), dpi=160)
    bars_r = ax1.barh(rfm_seg_plot["rfm_segment"], rfm_seg_plot["revenue"] / 1e6, color=NAVY)
    ax1.bar_label(
        bars_r,
        labels=[f"${r/1e6:.2f}M (n={c:,})" for r, c in zip(rfm_seg_plot["revenue"], rfm_seg_plot["customers"])],
        padding=4, fontsize=8, color=NAVY,
    )
    ax1.set_xlim(0, float(rfm_seg_plot["revenue"].max() / 1e6) * 1.38)
    ax1.set_title("RFM Segment Revenue & Customer Count", fontweight="bold", color=NAVY)
    ax1.set_xlabel("Valid Revenue ($ Millions)")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    if not basket_df.empty:
        top_b = basket_df.head(8).sort_values("lift", ascending=True)
        b_labels = [f"{shorten(a, 18)} + {shorten(b, 18)}" for a, b in zip(top_b["product_a"], top_b["product_b"])]
        bars_b = ax2.barh(b_labels, top_b["lift"], color=TEAL)
        ax2.bar_label(bars_b, fmt="%.2fx", padding=3, fontsize=8, color=NAVY)
        ax2.set_xlim(0, float(top_b["lift"].max()) * 1.22)
        ax2.set_title("Top Product Basket Pairs (Lift Score)", fontweight="bold", color=NAVY)
        ax2.set_xlabel("Association Lift (× random chance)")
    else:
        ax2.text(0.5, 0.5, "No pairs met min co-occurrence threshold", ha="center", va="center")
        ax2.set_title("Product Basket Pairs", fontweight="bold", color=NAVY)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(chart_dir / "08_rfm_segments_and_basket.png", dpi=160)
    plt.close(fig)

    return results


# ---------------------------------------------------------------------------
# PHASE 6: EXPORTS + DATA-DRIVEN REPORT
# ---------------------------------------------------------------------------
def export_all(
    source_label: str,
    audit: dict,
    sales_all: pd.DataFrame,
    sales_known: pd.DataFrame,
    cancelled_df: pd.DataFrame,
    results: dict,
    out_dir: Path,
) -> None:
    print(f"\n[Phase 6] Exporting SQL/Power BI tables & report to {out_dir} ...")
    sales_all.to_csv(out_dir / "cleaned_transactions_all.csv", index=False)
    sales_known.to_csv(out_dir / "cleaned_transactions_known_customers.csv", index=False)
    cancelled_df.to_csv(out_dir / "cancelled_returns_audit.csv", index=False)

    rfm_seg = (
        results["rfm"].groupby("rfm_segment", as_index=False)
        .agg(customers=("customer_id", "count"), total_rev=("monetary", "sum"), avg_freq=("frequency", "mean"))
        .sort_values("total_rev", ascending=False)
    )
    rfm_seg.to_csv(out_dir / "rfm_segment_summary.csv", index=False)

    fc_line = (
        f"MAPE = `{results['forecast_mape']:.2f}%` (MAE = `${results['forecast_mae']:,.2f}`)"
        if results["forecast_mape"] is not None
        else "Insufficient months"
    )
    peak_m = results["monthly"].loc[results["monthly"]["revenue"].idxmax()]
    low_m = results["monthly"].loc[results["monthly"]["revenue"].idxmin()]
    repeat_rate = float(results["cust_patterns"]["is_repeat"].mean() * 100)
    peak_hr = results["hourly"].loc[results["hourly"]["revenue"].idxmax()]
    top_basket_md = (
        results["basket"].head(5)[["product_a", "product_b", "co_occurrences", "confidence_a_to_b_pct", "lift"]].to_string(index=False)
        if not results["basket"].empty
        else "No product pairs met the minimum co-occurrence threshold (>=10 baskets)."
    )
    fc_table_md = (
        results["forecast"][["year_month", "forecast_revenue"]].to_string(index=False)
        if not results["forecast"].empty
        else "Insufficient history for 6-month forecast."
    )
    report = f"""# End-to-End Online Retail II Analytics Report

> **Source Used:** `{source_label}`
> **Honesty Note:** Every metric below was computed live by `online_retail_ii_pipeline.py` with zero fabricated numbers.

## 1. Data Cleaning Audit
- Raw rows loaded: **{audit['raw_rows']:,}**
- Exact duplicates found & removed: **{audit['exact_duplicates']:,}**
- Missing `Customer ID` in raw: **{audit['missing_customer_id_raw']:,}** (retained in `cleaned_transactions_all.csv` for accurate totals; excluded only from customer-level RFM/Cohorts/K-Means)
- Cancelled invoices / negative qty separated to audit table: **{audit['cancelled_or_neg_qty_rows']:,}**
- Invalid prices / zero qty removed: **{audit['invalid_price_or_zero_qty_rows']:,}**
- Non-product adjustment codes removed: **{audit['non_product_code_rows']:,}**
- Final clean valid sales rows (all): **{audit['clean_sales_all_rows']:,}**
- Final clean valid sales rows (known customers): **{audit['clean_sales_known_cust_rows']:,}**
- Anonymous guest revenue preserved in total: **`${audit['anonymous_sales_revenue']:,.2f}`**

## 2. Core Business KPIs
- **Total Valid Revenue:** `${results['total_revenue']:,.2f}`
- **Unique Invoices:** `{results['total_invoices']:,}`
- **Average Order Value (AOV):** `${results['overall_aov']:,.2f}`
- **Known Active Customers:** `{results['total_known_customers']:,}` (**{repeat_rate:.1f}% repeat rate**)
- **Peak Month:** `{peak_m['year_month']}` (`${peak_m['revenue']:,.2f}`, {int(peak_m['invoices']):,} invoices)
- **Slowest Month:** `{low_m['year_month']}` (`${low_m['revenue']:,.2f}`, {int(low_m['invoices']):,} invoices)
- **Peak Hour of Day:** `{int(peak_hr['hour']):02d}:00` (`${peak_hr['revenue']:,.2f}`)
- **Best K-Means Cluster Count:** `k = {results['best_k']}` (Silhouette = `{results['best_silhouette']:.3f}`)
- **Sales Forecast Holdout Accuracy:** {fc_line}

## 3. Top 5 Countries
```text
{results['country_perf'].head(5).to_string(index=False)}
```

## 4. RFM Segment Summary
```text
{rfm_seg.round(2).to_string(index=False)}
```

## 5. K-Means Cluster Profiles
```text
{results['cluster_profile'].to_string(index=False)}
```

## 6. Top 5 Product Basket Pairs (Cross-Sell Candidates)
```text
{top_basket_md}
```

## 7. Next 6-Month Sales Forecast (Deseasonalized Trend × Seasonal Index)
```text
{fc_table_md}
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
4. Align inventory replenishment & paid-media budgets with seasonal heatmap peaks and the peak buying hour (`{int(peak_hr['hour']):02d}:00`).
"""
    (out_dir / "ANALYSIS_REPORT.md").write_text(report, encoding="utf-8")
    print(f"  -> Done! Report saved to {out_dir / 'ANALYSIS_REPORT.md'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="End-to-End UCI Online Retail II Analytics Pipeline")
    parser.add_argument(
        "--demo-local",
        action="store_true",
        help="Smoke-test pipeline using local synthetic GlobalShop Online mapped to UCI schema.",
    )
    args = parser.parse_args()

    if args.demo_local:
        raw, label = load_local_smoke_test()
        out_dir = BASE_DIR / "outputs_smoke_test_globalshop"
    else:
        raw, label = load_real_uci()
        out_dir = BASE_DIR / "outputs_uci"

    chart_dir = out_dir / "charts"
    out_dir.mkdir(parents=True, exist_ok=True)
    chart_dir.mkdir(parents=True, exist_ok=True)

    raw_norm = normalize_columns(raw)
    print(f"  Loaded {len(raw_norm):,} rows x {len(raw_norm.columns)} columns.")
    sales_all, sales_known, cancelled_df, audit = clean_data(raw_norm)
    results = run_analytics(sales_all, sales_known, out_dir, chart_dir)
    export_all(label, audit, sales_all, sales_known, cancelled_df, results, out_dir)


if __name__ == "__main__":
    main()

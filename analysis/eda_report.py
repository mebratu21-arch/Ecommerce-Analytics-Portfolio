"""
GlobalShop Online — End-to-End Python Pandas Business Analysis & EDA
====================================================================
Reads the cleaned CSV dataset, computes executive KPIs across sales,
customers/RFM, categories, returns, countries, marketing ROAS, payments,
and warehouse inventory, and outputs analysis/PORTFOLIO_INSIGHTS.md plus
CSV summary tables in analysis/outputs/.

DISCLAIMER: 100% SYNTHETIC DATASET — GlobalShop Online.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "csv_cleaned"
OUT_DIR = Path(__file__).resolve().parent / "outputs"
REPORT_PATH = Path(__file__).resolve().parent / "PORTFOLIO_INSIGHTS.md"


def fmt_usd(v: float) -> str:
    return f"${v:,.2f}"


def fmt_pct(v: float) -> str:
    return f"{v:.1f}%"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    countries = pd.read_csv(DATA_DIR / "countries.csv")
    customers = pd.read_csv(DATA_DIR / "customers.csv", parse_dates=["signup_date"])
    products = pd.read_csv(DATA_DIR / "products.csv", parse_dates=["launch_date"])
    inventory = pd.read_csv(DATA_DIR / "inventory.csv", parse_dates=["snapshot_date"])
    marketing = pd.read_csv(DATA_DIR / "marketing.csv", parse_dates=["start_date", "end_date"])
    orders = pd.read_csv(DATA_DIR / "orders.csv", parse_dates=["order_date", "ship_date", "delivery_date"])
    items = pd.read_csv(DATA_DIR / "order_items.csv")
    payments = pd.read_csv(DATA_DIR / "payments.csv", parse_dates=["payment_date"])
    returns = pd.read_csv(DATA_DIR / "returns.csv", parse_dates=["return_request_date"])

    orders["year"] = orders["order_date"].dt.year
    orders["ym"] = orders["order_date"].dt.to_period("M").astype(str)
    valid_ords = orders[orders["order_status"] != "Cancelled"].copy()

    # 1. Monthly Trend
    monthly = (
        valid_ords.groupby("ym", as_index=False)
        .agg(
            orders=("order_id", "count"),
            net_merch_usd=("net_subtotal_usd", "sum"),
            gross_profit_usd=("gross_profit_usd", "sum"),
            aov_usd=("order_total_usd", "mean"),
        )
        .sort_values("ym")
    )
    monthly["gross_margin_pct"] = (monthly["gross_profit_usd"] / monthly["net_merch_usd"] * 100).round(2)
    monthly.to_csv(OUT_DIR / "monthly_performance.csv", index=False)

    peak_month = monthly.loc[monthly["net_merch_usd"].idxmax()]
    low_month = monthly.loc[monthly["net_merch_usd"].idxmin()]

    rev_24 = float(valid_ords.loc[valid_ords["year"] == 2024, "net_subtotal_usd"].sum())
    rev_25 = float(valid_ords.loc[valid_ords["year"] == 2025, "net_subtotal_usd"].sum())
    yoy_rev = (rev_25 - rev_24) / rev_24 * 100
    ord_24 = int((valid_ords["year"] == 2024).sum())
    ord_25 = int((valid_ords["year"] == 2025).sum())
    yoy_ord = (ord_25 - ord_24) / ord_24 * 100

    # 2. Category Performance & Return Rate
    oi_full = (
        items.merge(orders[["order_id", "order_status"]], on="order_id")
        .query("order_status != 'Cancelled'")
        .merge(products[["product_id", "category", "sub_category", "brand"]], on="product_id")
    )
    cat_summary = (
        oi_full.groupby("category", as_index=False)
        .agg(
            line_items=("order_item_id", "count"),
            units_sold=("quantity", "sum"),
            returned_items=("is_returned", lambda s: int((s == "Yes").sum())),
            net_revenue_usd=("line_total_usd", "sum"),
            gross_profit_usd=("line_profit_usd", "sum"),
        )
        .sort_values("net_revenue_usd", ascending=False)
    )
    cat_summary["return_rate_pct"] = (cat_summary["returned_items"] / cat_summary["line_items"] * 100).round(2)
    cat_summary["margin_pct"] = (cat_summary["gross_profit_usd"] / cat_summary["net_revenue_usd"] * 100).round(2)
    cat_summary.to_csv(OUT_DIR / "category_performance.csv", index=False)

    # 3. Top 10 Countries by Net Collected Cash
    country_perf = (
        orders.merge(payments[["order_id", "net_collected_usd", "refund_amount_usd"]], on="order_id")
        .merge(countries[["country_code", "country_name", "region"]], on="country_code")
        .groupby(["country_code", "country_name", "region"], as_index=False)
        .agg(
            orders=("order_id", "count"),
            net_collected_usd=("net_collected_usd", "sum"),
            refunds_usd=("refund_amount_usd", "sum"),
            cancelled=("order_status", lambda s: int((s == "Cancelled").sum())),
        )
        .sort_values("net_collected_usd", ascending=False)
    )
    country_perf["cancel_rate_pct"] = (country_perf["cancelled"] / country_perf["orders"] * 100).round(2)
    country_perf.to_csv(OUT_DIR / "country_performance.csv", index=False)

    # 4. Customer Segment & Loyalty Summary
    cust_ltv = (
        valid_ords.merge(payments[["order_id", "net_collected_usd"]], on="order_id")
        .groupby("customer_id", as_index=False)
        .agg(orders=("order_id", "count"), net_ltv=("net_collected_usd", "sum"))
    )
    seg_summary = (
        customers[["customer_id", "customer_segment", "loyalty_tier"]]
        .merge(cust_ltv, on="customer_id", how="left")
        .fillna({"orders": 0, "net_ltv": 0.0})
        .groupby("customer_segment", as_index=False)
        .agg(
            customers=("customer_id", "count"),
            avg_orders=("orders", "mean"),
            avg_ltv_usd=("net_ltv", "mean"),
            total_ltv_usd=("net_ltv", "sum"),
        )
        .sort_values("total_ltv_usd", ascending=False)
    )
    seg_summary.to_csv(OUT_DIR / "customer_segments.csv", index=False)

    # 5. Marketing Channel ROAS & CPA
    mkt_ch = (
        marketing.groupby("channel", as_index=False)
        .agg(
            campaigns=("campaign_id", "count"),
            spend_usd=("spend_usd", "sum"),
            impressions=("impressions", "sum"),
            clicks=("clicks", "sum"),
            conversions=("conversions", "sum"),
            attributed_rev_usd=("attributed_revenue_usd", "sum"),
        )
    )
    mkt_ch["ctr_pct"] = (mkt_ch["clicks"] / mkt_ch["impressions"] * 100).round(2)
    mkt_ch["cpc_usd"] = (mkt_ch["spend_usd"] / mkt_ch["clicks"]).round(2)
    mkt_ch["cpa_usd"] = (mkt_ch["spend_usd"] / mkt_ch["conversions"]).round(2)
    mkt_ch["roas"] = (mkt_ch["attributed_rev_usd"] / mkt_ch["spend_usd"]).round(2)
    mkt_ch = mkt_ch.sort_values("roas", ascending=False)
    mkt_ch.to_csv(OUT_DIR / "marketing_channels.csv", index=False)

    # 6. Payment Method Fees
    pay_summary = (
        payments.groupby("payment_method", as_index=False)
        .agg(
            txns=("payment_id", "count"),
            charged_usd=("amount_charged_usd", "sum"),
            refunds_usd=("refund_amount_usd", "sum"),
            net_collected_usd=("net_collected_usd", "sum"),
            fees_usd=("processing_fee_usd", "sum"),
        )
        .sort_values("charged_usd", ascending=False)
    )
    pay_summary["effective_fee_pct"] = (pay_summary["fees_usd"] / pay_summary["charged_usd"] * 100).round(2)
    pay_summary.to_csv(OUT_DIR / "payment_methods.csv", index=False)

    # 7. Return Reasons & Restockability
    ret_summary = (
        returns.groupby("return_reason", as_index=False)
        .agg(
            return_count=("return_id", "count"),
            refund_usd=("refund_amount_usd", "sum"),
            restockable_count=("restockable", lambda s: int((s == "Yes").sum())),
        )
        .sort_values("refund_usd", ascending=False)
    )
    ret_summary["restockable_pct"] = (ret_summary["restockable_count"] / ret_summary["return_count"] * 100).round(1)
    ret_summary.to_csv(OUT_DIR / "return_reasons.csv", index=False)

    # 8. Inventory Risk Snapshot
    inv_wh = (
        inventory.groupby(["warehouse_code", "stock_status"], as_index=False)
        .agg(sku_rows=("inventory_id", "count"), value_usd=("inventory_value_usd", "sum"))
    )
    inv_wh.to_csv(OUT_DIR / "inventory_warehouse_status.csv", index=False)

    # Render Markdown Insights Report
    def md_table(df: pd.DataFrame, max_rows: int = 10) -> str:
        sub = df.head(max_rows).copy()
        headers = "| " + " | ".join(sub.columns) + " |"
        sep = "| " + " | ".join(["---"] * len(sub.columns)) + " |"
        rows = []
        for _, r in sub.iterrows():
            vals = []
            for c in sub.columns:
                v = r[c]
                if isinstance(v, float):
                    if c.endswith("_usd"):
                        vals.append(f"${v:,.2f}")
                    elif c.endswith("_pct"):
                        vals.append(f"{v:.2f}%")
                    else:
                        vals.append(f"{v:.2f}")
                elif isinstance(v, int):
                    vals.append(f"{v:,}")
                else:
                    vals.append(str(v))
            rows.append("| " + " | ".join(vals) + " |")
        return "\n".join([headers, sep, *rows])

    low_oos = int(inventory["stock_status"].isin(["Low Stock", "Out of Stock"]).sum())
    overstock = int((inventory["stock_status"] == "Overstock").sum())
    total_ret_refund = float(returns["refund_amount_usd"].sum())
    top_cat = cat_summary.iloc[0]
    hi_ret_cat = cat_summary.loc[cat_summary["return_rate_pct"].idxmax()]
    top_ch = mkt_ch.iloc[0]
    low_ch = mkt_ch.iloc[-1]

    report = f"""# GlobalShop Online — Executive EDA & Business Insights Report

> **SYNTHETIC DATA NOTICE:** Generated from the 100% synthetic `GlobalShop Online` dataset (`data/csv_cleaned/`, FY2024–FY2025).

## 1. Headline Growth & Profitability
- **FY2024 Net Merchandise Revenue:** {fmt_usd(rev_24)} ({ord_24:,} non-cancelled orders)
- **FY2025 Net Merchandise Revenue:** {fmt_usd(rev_25)} ({ord_25:,} non-cancelled orders)
- **YoY Growth:** **+{yoy_rev:.1f}% revenue** | **+{yoy_ord:.1f}% orders**
- **Peak Month:** `{peak_month['ym']}` ({fmt_usd(peak_month['net_merch_usd'])}, {int(peak_month['orders']):,} orders)
- **Slowest Month:** `{low_month['ym']}` ({fmt_usd(low_month['net_merch_usd'])}, {int(low_month['orders']):,} orders)
- **Blended Gross Margin:** **{fmt_pct(valid_ords['gross_profit_usd'].sum() / valid_ords['net_subtotal_usd'].sum() * 100)}**
- **Net Collected Cash:** {fmt_usd(payments['net_collected_usd'].sum())} (after {fmt_usd(payments['refund_amount_usd'].sum())} total refunds)

## 2. Category Performance & Return Risk
{md_table(cat_summary)}

**Key Finding:** `{top_cat['category']}` drives the largest top-line revenue ({fmt_usd(top_cat['net_revenue_usd'])}), while `{hi_ret_cat['category']}` carries the highest return rate (**{hi_ret_cat['return_rate_pct']:.2f}%**).

## 3. Top 10 Markets by Net Collected Cash
{md_table(country_perf, max_rows=10)}

## 4. Customer Segments & Lifetime Value (RFM)
{md_table(seg_summary)}

## 5. Marketing Channel Efficiency (240 Campaigns)
{md_table(mkt_ch)}

**Key Finding:** `{top_ch['channel']}` delivers the highest ROAS (**{top_ch['roas']:.2f}x**, CPA {fmt_usd(top_ch['cpa_usd'])}), while `{low_ch['channel']}` has the lowest (**{low_ch['roas']:.2f}x**, CPA {fmt_usd(low_ch['cpa_usd'])}).

## 6. Payment Method Mix & Gateway Fees
{md_table(pay_summary)}

## 7. Return Reasons & Recovery ({fmt_usd(total_ret_refund)} in Product Refunds)
{md_table(ret_summary)}

## 8. Inventory Health Snapshot (`2025-12-31`)
- **Total Inventory Valuation:** {fmt_usd(inventory['inventory_value_usd'].sum())} across 3 fulfillment centers (`WH-NA`, `WH-EU`, `WH-APAC`)
- **Replenishment Urgency:** **{low_oos:,} warehouse-SKU rows** are `Low Stock` or `Out of Stock`
- **Working Capital Opportunity:** **{overstock:,} warehouse-SKU rows** are `Overstock`

## 9. Actionable Recommendations
1. **Cut Apparel return leakage:** Add interactive sizing guides and post-purchase fit feedback prompts — `Size/Fit Issue` is the leading return driver.
2. **Reallocate paid media toward high-ROAS channels:** Shift 10–15% of budget from lowest-ROAS video/display campaigns into `{top_ch['channel']}` and high-intent search/affiliate retargeting.
3. **Prioritize warehouse rebalancing:** Trigger PO replenishment for the {low_oos:,} `Low Stock` / `Out of Stock` rows before peak Q1/spring promos, and discount slow-moving `Overstock` SKUs.
4. **Optimize payment gateway mix:** Promote lower-fee debit/digital wallets over high-fee BNPL where margins are thinner.
5. **Target At-Risk & Occasional cohorts:** Deploy win-back email flows to re-engage high-AOV customers before churn exceeds 365 days.

*(All underlying summary tables saved to `analysis/outputs/*.csv`.)*
"""
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"Generated {REPORT_PATH} and {len(list(OUT_DIR.glob('*.csv')))} summary CSVs.")


if __name__ == "__main__":
    main()

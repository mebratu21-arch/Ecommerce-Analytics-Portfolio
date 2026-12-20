"""
GlobalShop Online — Comprehensive Dataset Verification & QA Audit
=================================================================
Verifies both RAW and CLEANED CSVs and Excel 365 workbooks for:
- Exact row counts & schema completeness
- Duplicate detection (present in Raw, zero in Cleaned)
- 100% referential integrity (FK -> PK) across all 9 tables
- Temporal / lifecycle consistency
- Mathematical consistency to $0.01 across revenue, discounts, tax, COGS, refunds, payments
- Executive KPI summary for portfolio documentation
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import openpyxl
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "csv_raw"
CLEAN_DIR = BASE_DIR / "data" / "csv_cleaned"
EXCEL_DIR = BASE_DIR / "data" / "excel"

FILES = {
    "Countries": "countries.csv",
    "Customers": "customers.csv",
    "Products": "products.csv",
    "Inventory": "inventory.csv",
    "Marketing": "marketing.csv",
    "Orders": "orders.csv",
    "Order_Items": "order_items.csv",
    "Payments": "payments.csv",
    "Returns": "returns.csv",
}

PKS = {
    "Countries": "country_code",
    "Customers": "customer_id",
    "Products": "product_id",
    "Inventory": "inventory_id",
    "Marketing": "campaign_id",
    "Orders": "order_id",
    "Order_Items": "order_item_id",
    "Payments": "payment_id",
    "Returns": "return_id",
}


def load_set(folder: Path) -> dict[str, pd.DataFrame]:
    return {k: pd.read_csv(folder / v) for k, v in FILES.items()}


def assert_close(series_diff: pd.Series, tol: float, label: str, failures: list[str]) -> None:
    max_err = float(series_diff.abs().max())
    bad = int((series_diff.abs() > tol).sum())
    status = "PASS" if bad == 0 else "FAIL"
    print(f"  [{status}] {label}: max_err=${max_err:.4f}, violations={bad}")
    if bad > 0:
        failures.append(f"{label}: {bad} violations (max_err={max_err:.4f})")


def main() -> None:
    failures: list[str] = []
    raw = load_set(RAW_DIR)
    clean = load_set(CLEAN_DIR)

    print("=== 1. ROW COUNTS (RAW vs CLEANED) ===")
    for t in FILES:
        r_dup = int(raw[t].duplicated(subset=[PKS[t]]).sum())
        c_dup = int(clean[t].duplicated(subset=[PKS[t]]).sum())
        print(f"  {t:12s} | Raw: {len(raw[t]):6,} (dups={r_dup:3d}) | Clean: {len(clean[t]):6,} (dups={c_dup:2d})")
        if c_dup != 0:
            failures.append(f"Cleaned {t} has {c_dup} duplicate PKs")

    # Verify minimum required sizes
    checks = [
        ("Customers", len(clean["Customers"]) == 5000),
        ("Products", len(clean["Products"]) == 500),
        ("Orders", len(clean["Orders"]) == 20000),
        ("Order_Items >= 40000", len(clean["Order_Items"]) >= 40000),
        ("Payments", len(clean["Payments"]) == 20000),
    ]
    for lbl, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] Target size: {lbl}")
        if not ok:
            failures.append(f"Target size failed: {lbl}")

    print("\n=== 2. REFERENTIAL INTEGRITY (CLEANED) ===")
    fk_checks = [
        ("Customers", "country_code", "Countries", "country_code"),
        ("Inventory", "product_id", "Products", "product_id"),
        ("Orders", "customer_id", "Customers", "customer_id"),
        ("Orders", "country_code", "Countries", "country_code"),
        ("Orders", "campaign_id", "Marketing", "campaign_id"),
        ("Order_Items", "order_id", "Orders", "order_id"),
        ("Order_Items", "product_id", "Products", "product_id"),
        ("Payments", "order_id", "Orders", "order_id"),
        ("Payments", "customer_id", "Customers", "customer_id"),
        ("Returns", "order_id", "Orders", "order_id"),
        ("Returns", "order_item_id", "Order_Items", "order_item_id"),
        ("Returns", "customer_id", "Customers", "customer_id"),
        ("Returns", "product_id", "Products", "product_id"),
        ("Marketing", "target_country_code", "Countries", "country_code"),
    ]
    for ct, cc, pt, pc in fk_checks:
        non_null = clean[ct][cc].dropna()
        missing = int((~non_null.isin(clean[pt][pc])).sum())
        status = "PASS" if missing == 0 else "FAIL"
        print(f"  [{status}] {ct}.{cc} -> {pt}.{pc} (orphans={missing})")
        if missing > 0:
            failures.append(f"FK orphan: {ct}.{cc} -> {pt}.{pc} ({missing})")

    print("\n=== 3. TEMPORAL & LIFECYCLE CONSISTENCY (CLEANED) ===")
    ords = clean["Orders"].copy()
    ords["od"] = pd.to_datetime(ords["order_date"])
    ords["sd"] = pd.to_datetime(ords["ship_date"])
    ords["dd"] = pd.to_datetime(ords["delivery_date"])
    cust_su = pd.to_datetime(clean["Customers"].set_index("customer_id")["signup_date"]).to_dict()
    ords["su"] = ords["customer_id"].map(cust_su)

    for lbl, bad in [
        ("order_date in 2024-01-01..2025-12-31", int(((ords["od"] < "2024-01-01") | (ords["od"] > "2025-12-31")).sum())),
        ("order_date >= customer.signup_date", int((ords["od"] < ords["su"]).sum())),
        ("ship_date >= order_date", int((ords["sd"].notna() & (ords["sd"] < ords["od"])).sum())),
        ("delivery_date >= ship_date", int((ords["dd"].notna() & (ords["dd"] < ords["sd"])).sum())),
    ]:
        print(f"  [{'PASS' if bad == 0 else 'FAIL'}] {lbl} (violations={bad})")
        if bad > 0:
            failures.append(f"Temporal: {lbl} ({bad})")

    ret = clean["Returns"].copy()
    ret["req"] = pd.to_datetime(ret["return_request_date"])
    ord_dd = ords.set_index("order_id")["dd"].to_dict()
    ret["dd"] = ret["order_id"].map(ord_dd)
    bad_ret_dt = int((ret["req"] < ret["dd"]).sum())
    print(f"  [{'PASS' if bad_ret_dt == 0 else 'FAIL'}] return_request_date >= delivery_date (violations={bad_ret_dt})")
    if bad_ret_dt > 0:
        failures.append(f"Temporal return_request_date ({bad_ret_dt})")

    print("\n=== 4. MATHEMATICAL CONSISTENCY (CLEANED) ===")
    oi = clean["Order_Items"]
    assert_close(oi["gross_line_amount_usd"] - (oi["quantity"] * oi["unit_price_usd"]), 0.01, "OI gross = qty * price", failures)
    assert_close(oi["discount_amount_usd"] - (oi["gross_line_amount_usd"] * oi["discount_pct"]).round(2), 0.01, "OI discount = gross * pct", failures)
    assert_close(oi["line_total_usd"] - (oi["gross_line_amount_usd"] - oi["discount_amount_usd"]), 0.01, "OI line_total = gross - disc", failures)
    assert_close(oi["line_cost_usd"] - (oi["quantity"] * oi["unit_cost_usd"]), 0.01, "OI cost = qty * unit_cost", failures)
    assert_close(oi["line_profit_usd"] - (oi["line_total_usd"] - oi["line_cost_usd"]), 0.01, "OI profit = line_total - cost", failures)

    agg = oi.groupby("order_id").agg(
        qty=("quantity", "sum"),
        gross=("gross_line_amount_usd", "sum"),
        disc=("discount_amount_usd", "sum"),
        net=("line_total_usd", "sum"),
        cogs=("line_cost_usd", "sum"),
    ).reset_index()
    m = ords.merge(agg, on="order_id")
    assert_close(m["item_count"] - m["qty"], 0.0, "Orders item_count = SUM(OI.qty)", failures)
    assert_close(m["gross_subtotal_usd"] - m["gross"], 0.02, "Orders gross = SUM(OI.gross)", failures)
    assert_close(m["discount_amount_usd"] - m["disc"], 0.02, "Orders disc = SUM(OI.disc)", failures)
    assert_close(m["net_subtotal_usd"] - (m["gross_subtotal_usd"] - m["discount_amount_usd"]), 0.02, "Orders net = gross - disc", failures)
    assert_close(m["order_total_usd"] - (m["net_subtotal_usd"] + m["shipping_fee_usd"] + m["tax_amount_usd"]), 0.02, "Orders total = net + ship + tax", failures)
    assert_close(m["cogs_total_usd"] - m["cogs"], 0.02, "Orders cogs = SUM(OI.cost)", failures)
    assert_close(m["gross_profit_usd"] - (m["net_subtotal_usd"] - m["cogs_total_usd"]), 0.02, "Orders profit = net - cogs", failures)

    pay = clean["Payments"]
    mp = pay.merge(ords[["order_id", "order_total_usd", "order_status"]], on="order_id", suffixes=("_pay", "_ord"))
    assert_close(mp["order_total_usd_pay"] - mp["order_total_usd_ord"], 0.01, "Payments.order_total = Orders.order_total", failures)
    assert_close(pay["net_collected_usd"] - (pay["amount_charged_usd"] - pay["refund_amount_usd"]), 0.01, "Payments net = charged - refund", failures)

    assert_close(ret["refund_amount_usd"] - (ret["refund_subtotal_usd"] + ret["refund_tax_usd"]), 0.01, "Returns refund = subtotal + tax", failures)
    ret_by_ord = ret.groupby("order_id")["refund_amount_usd"].sum()
    pr_orders = ords[ords["order_status"].isin(["Returned", "Partially Returned"])]["order_id"]
    m_ret = pay[pay["order_id"].isin(pr_orders)].set_index("order_id")["refund_amount_usd"] - ret_by_ord.reindex(pr_orders).fillna(0)
    assert_close(m_ret, 0.02, "Payments.refund = SUM(Returns.refund) for returned orders", failures)

    inv = clean["Inventory"]
    assert_close(inv["stock_available"] - (inv["stock_on_hand"] - inv["stock_reserved"]), 0.0, "Inventory avail = on_hand - reserved", failures)
    assert_close(inv["inventory_value_usd"] - (inv["stock_on_hand"] * inv["unit_cost_usd"]), 0.02, "Inventory value = on_hand * cost", failures)

    mkt = clean["Marketing"]
    assert_close(mkt["roas"] - (mkt["attributed_revenue_usd"] / mkt["spend_usd"]).round(2), 0.01, "Marketing ROAS = rev / spend", failures)

    print("\n=== 5. EXCEL WORKBOOK VERIFICATION ===")
    for fname, expected_extra in [
        ("GlobalShop_Online_Raw.xlsx", 0),
        ("GlobalShop_Online_Cleaned.xlsx", 1),
    ]:
        fpath = EXCEL_DIR / fname
        ok = fpath.exists()
        print(f"  [{'PASS' if ok else 'FAIL'}] Exists: {fname} ({fpath.stat().st_size / (1024*1024):.2f} MB)" if ok else f"  [FAIL] Missing: {fname}")
        if ok:
            wb = openpyxl.load_workbook(fpath, read_only=True, data_only=False)
            sheets = wb.sheetnames
            wb.close()
            needed = {"Overview", "Data_Dictionary"} | set(FILES.keys()) | ({"Data_Quality_Log"} if expected_extra else set())
            missing_s = needed - set(sheets)
            print(f"  [{'PASS' if not missing_s else 'FAIL'}] Sheets ({len(sheets)}): {sheets}")
            if missing_s:
                failures.append(f"{fname} missing sheets: {missing_s}")

    print("\n=== 6. EXECUTIVE BUSINESS KPI SNAPSHOT (CLEANED) ===")
    ords["year"] = ords["od"].dt.year
    valid_ords = ords[ords["order_status"] != "Cancelled"]
    rev_2024 = valid_ords[valid_ords["year"] == 2024]["net_subtotal_usd"].sum()
    rev_2025 = valid_ords[valid_ords["year"] == 2025]["net_subtotal_usd"].sum()
    yoy = (rev_2025 - rev_2024) / rev_2024 * 100
    print(f"  Total Orders           : {len(ords):,}")
    print(f"  Order Status Mix       :\n{ords['order_status'].value_counts(normalize=True).mul(100).round(2).to_string()}")
    print(f"  Total Net Merch (2024) : ${rev_2024:,.2f}")
    print(f"  Total Net Merch (2025) : ${rev_2025:,.2f}  (YoY: +{yoy:.1f}%)")
    print(f"  Total Order Value      : ${ords['order_total_usd'].sum():,.2f}")
    print(f"  Total Net Cash Collect : ${pay['net_collected_usd'].sum():,.2f}")
    print(f"  Total Refunds Issued   : ${pay['refund_amount_usd'].sum():,.2f} (Returns table: ${ret['refund_amount_usd'].sum():,.2f})")
    print(f"  Total Processing Fees  : ${pay['processing_fee_usd'].sum():,.2f}")
    print(f"  Total Gross Profit     : ${valid_ords['gross_profit_usd'].sum():,.2f} (Margin: {valid_ords['gross_profit_usd'].sum()/valid_ords['net_subtotal_usd'].sum()*100:.1f}%)")
    print(f"  Avg Order Value (AOV)  : ${valid_ords['order_total_usd'].mean():,.2f}")
    print(f"  Line-Item Return Rate  : {len(ret)/len(oi[oi['order_id'].isin(valid_ords['order_id'])])*100:.2f}%")
    print(f"  Marketing Spend (2 yrs): ${mkt['spend_usd'].sum():,.2f}")
    print(f"  Attributed Rev (Mkt)   : ${mkt['attributed_revenue_usd'].sum():,.2f} (Blended ROAS: {mkt['attributed_revenue_usd'].sum()/mkt['spend_usd'].sum():.2f}x)")
    print(f"  Inventory Total Value  : ${inv['inventory_value_usd'].sum():,.2f}")
    print(f"  Low / Out-of-Stock SKUs: {int(inv['stock_status'].isin(['Low Stock', 'Out of Stock']).sum()):,} warehouse rows")

    print("\n=== FINAL VERIFICATION RESULT ===")
    if failures:
        print(f"FAILED with {len(failures)} issues:")
        for f in failures:
            print("  -", f)
        raise SystemExit(1)
    else:
        print("ALL CHECKS PASSED WITH ZERO ERRORS!")


if __name__ == "__main__":
    main()

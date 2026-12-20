"""
GlobalShop Online — Data Cleaning Pipeline & Excel 365 Exporter
===============================================================
1. Reads RAW dirty CSV files from data/csv_raw/.
2. Applies a transparent, auditable Senior Data Engineer cleaning pipeline:
   - Standardizes whitespace & casing on text/key columns
   - Normalizes placeholder tokens ("N/A", "unknown", "") to proper NULLs
   - Removes exact duplicate records (keeps first valid occurrence)
   - Mathematically recomputes blanked revenue/total fields
   - Safely imputes recoverable attributes using cross-table lookups or medians
   - Preserves honest NULLs for unrecoverable PII/external references (logged explicitly)
3. Saves cleaned CSVs + data_quality_log.csv to data/csv_cleaned/.
4. Exports two executive-grade Excel 365 workbooks:
   - data/excel/GlobalShop_Online_Raw.xlsx
   - data/excel/GlobalShop_Online_Cleaned.xlsx

DISCLAIMER: 100% SYNTHETIC DATASET — NOT REAL CUSTOMER OR COMPANY DATA.
"""

from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import xlsxwriter

BASE_DIR = Path(__file__).resolve().parent
RAW_CSV_DIR = BASE_DIR / "data" / "csv_raw"
CLEAN_CSV_DIR = BASE_DIR / "data" / "csv_cleaned"
EXCEL_DIR = BASE_DIR / "data" / "excel"

TABLE_FILES = [
    ("Customers", "customers.csv"),
    ("Products", "products.csv"),
    ("Orders", "orders.csv"),
    ("Order_Items", "order_items.csv"),
    ("Payments", "payments.csv"),
    ("Returns", "returns.csv"),
    ("Marketing", "marketing.csv"),
    ("Inventory", "inventory.csv"),
    ("Countries", "countries.csv"),
]

PRIMARY_KEYS = {
    "Customers": "customer_id",
    "Products": "product_id",
    "Orders": "order_id",
    "Order_Items": "order_item_id",
    "Payments": "payment_id",
    "Returns": "return_id",
    "Marketing": "campaign_id",
    "Inventory": "inventory_id",
    "Countries": "country_code",
}

CURRENCY_COLS = {
    "unit_cost_usd", "unit_price_usd", "base_shipping_fee_usd",
    "free_shipping_threshold_usd", "inventory_value_usd", "budget_usd",
    "spend_usd", "attributed_revenue_usd", "cpc_usd", "cpa_usd",
    "gross_subtotal_usd", "discount_amount_usd", "net_subtotal_usd",
    "shipping_fee_usd", "tax_amount_usd", "order_total_usd",
    "cogs_total_usd", "gross_profit_usd", "gross_line_amount_usd",
    "line_total_usd", "line_cost_usd", "line_profit_usd",
    "amount_charged_usd", "refund_amount_usd", "net_collected_usd",
    "processing_fee_usd", "refund_subtotal_usd", "refund_tax_usd",
}

PCT_COLS = {"vat_tax_rate", "discount_pct"}
PCT_100_COLS = {"gross_margin_pct", "ctr_pct"}
INT_COLS = {
    "avg_delivery_days", "review_count", "stock_on_hand", "stock_reserved",
    "stock_available", "safety_stock", "reorder_level", "reorder_quantity",
    "lead_time_days", "impressions", "clicks", "conversions", "item_count",
    "quantity", "installments", "quantity_returned",
}
DATE_COLS = {
    "date_of_birth", "signup_date", "launch_date", "last_restock_date",
    "next_restock_date", "snapshot_date", "start_date", "end_date",
    "order_date", "ship_date", "delivery_date", "payment_date",
    "return_request_date", "return_completed_date",
}


def strip_str_series(s: pd.Series) -> Tuple[pd.Series, int]:
    mask = s.notna()
    before = s[mask].astype(str)
    after = before.str.strip()
    changed = int((before != after).sum())
    out = s.copy()
    out.loc[mask] = after
    return out, changed


def clean_all_tables() -> Tuple[Dict[str, pd.DataFrame], Dict[str, pd.DataFrame], pd.DataFrame, pd.DataFrame]:
    raw: Dict[str, pd.DataFrame] = {}
    for name, fname in TABLE_FILES:
        raw[name] = pd.read_csv(RAW_CSV_DIR / fname, dtype=str, keep_default_na=True)
    dd_df = pd.read_csv(RAW_CSV_DIR / "data_dictionary.csv", dtype=str)

    # Create working copies with typed numeric conversions for cleaning
    clean: Dict[str, pd.DataFrame] = {}
    for name, _ in TABLE_FILES:
        df = pd.read_csv(RAW_CSV_DIR / dict(TABLE_FILES)[name], keep_default_na=True)
        clean[name] = df

    logs: List[Dict[str, Any]] = []

    def log_action(table: str, column: str, issue_type: str, action: str, count: int) -> None:
        logs.append({
            "table_name": table,
            "column_name": column,
            "issue_type": issue_type,
            "cleaning_action": action,
            "rows_affected": int(count),
        })

    # 1. Deduplicate all tables by primary key
    for name, pk in PRIMARY_KEYS.items():
        df = clean[name]
        before = len(df)
        df = df.drop_duplicates(subset=[pk], keep="first").copy()
        removed = before - len(df)
        if removed > 0:
            log_action(name, pk, "Duplicate Records", f"Removed duplicate rows by {pk} (kept first)", removed)
        df = df.sort_values(by=pk).reset_index(drop=True)
        clean[name] = df

    # 2. Countries (clean trim check)
    # Already clean lookup; ensure uppercase country_code
    clean["Countries"]["country_code"] = clean["Countries"]["country_code"].astype(str).str.strip().str.upper()

    # 3. Customers
    cust = clean["Customers"]
    # Country code: trim & upper
    s_before = cust["country_code"].astype(str)
    cust["country_code"] = cust["country_code"].str.strip().str.upper()
    chg = int((s_before != cust["country_code"]).sum())
    log_action("Customers", "country_code", "Casing / Whitespace", "Trimmed whitespace and uppercased ISO code", chg)

    # Email: trim & lower
    m = cust["email"].notna()
    e_before = cust.loc[m, "email"].astype(str)
    e_after = e_before.str.strip().str.lower()
    chg = int((e_before != e_after).sum())
    cust.loc[m, "email"] = e_after
    log_action("Customers", "email", "Casing / Whitespace", "Trimmed whitespace and lowercased email", chg)
    log_action("Customers", "email", "Missing Values", "Preserved genuine NULLs (unrecoverable PII)", int(cust["email"].isna().sum()))

    # City: trim & title case (preserving common city spellings)
    m = cust["city"].notna()
    c_before = cust.loc[m, "city"].astype(str)
    c_after = c_before.str.strip().str.title()
    # Fix small title-case edge cases like "De " / "Rio De Janeiro"
    c_after = c_after.str.replace(" De ", " de ", regex=False)
    chg = int((c_before != c_after).sum())
    cust.loc[m, "city"] = c_after
    log_action("Customers", "city", "Casing / Whitespace", "Trimmed whitespace and standardized title case", chg)
    log_action("Customers", "city", "Missing Values", "Imputed missing city with country modal/default city", int(cust["city"].isna().sum()))
    # Impute missing customer city with most frequent city in that country
    cc_mode_city = cust.dropna(subset=["city"]).groupby("country_code")["city"].agg(lambda x: x.mode().iloc[0]).to_dict()
    na_city = cust["city"].isna()
    cust.loc[na_city, "city"] = cust.loc[na_city, "country_code"].map(cc_mode_city).fillna("Unknown")

    # Phone placeholders "N/A" -> NULL
    ph_na = cust["phone"].astype(str).str.strip().str.upper().isin(["N/A", "NA", "NONE", ""])
    ph_na_cnt = int((ph_na & cust["phone"].notna()).sum())
    cust.loc[ph_na, "phone"] = np.nan
    log_action("Customers", "phone", "Placeholder Token", "Converted 'N/A' / blank tokens to proper NULL", ph_na_cnt)
    log_action("Customers", "phone", "Missing Values", "Preserved honest NULLs (unrecoverable PII)", int(cust["phone"].isna().sum()))

    # Gender placeholders & NULLs -> "Prefer not to say"
    g_mask = cust["gender"].isna() | cust["gender"].astype(str).str.strip().str.lower().isin(["unknown", "n/a", ""])
    g_cnt = int(g_mask.sum())
    cust.loc[g_mask, "gender"] = "Prefer not to say"
    log_action("Customers", "gender", "Missing / Placeholder", "Standardized NULL & 'unknown' to 'Prefer not to say'", g_cnt)

    # DOB & postal_code honest NULLs
    log_action("Customers", "date_of_birth", "Missing Values", "Preserved honest NULLs (unrecoverable PII)", int(cust["date_of_birth"].isna().sum()))
    log_action("Customers", "postal_code", "Missing Values", "Preserved honest NULLs (unrecoverable address)", int(cust["postal_code"].isna().sum()))
    clean["Customers"] = cust

    # 4. Products
    prod = clean["Products"]
    cat_map = {
        "electronics": "Electronics",
        "apparel & fashion": "Apparel & Fashion",
        "home & kitchen": "Home & Kitchen",
        "beauty & personal care": "Beauty & Personal Care",
        "sports & outdoors": "Sports & Outdoors",
        "books & stationery": "Books & Stationery",
        "toys & games": "Toys & Games",
        "pet supplies": "Pet Supplies",
    }
    cb = prod["category"].astype(str)
    prod["category"] = cb.str.strip().str.lower().map(cat_map).fillna(cb.str.strip())
    log_action("Products", "category", "Casing / Whitespace", "Trimmed and standardized to canonical category names", int((cb != prod["category"]).sum()))

    # Brand missing -> "Generic / Unbranded"
    nb = int(prod["brand"].isna().sum())
    prod["brand"] = prod["brand"].fillna("Generic / Unbranded")
    log_action("Products", "brand", "Missing Values", "Imputed missing brand with 'Generic / Unbranded'", nb)

    # Rating & weight missing -> category median
    nr = int(prod["rating_avg"].isna().sum())
    prod["rating_avg"] = prod.groupby("category")["rating_avg"].transform(lambda s: s.fillna(round(s.median(), 1)))
    log_action("Products", "rating_avg", "Missing Values", "Imputed missing ratings with category median", nr)

    nw = int(prod["weight_kg"].isna().sum())
    prod["weight_kg"] = prod.groupby("category")["weight_kg"].transform(lambda s: s.fillna(round(s.median(), 2)))
    log_action("Products", "weight_kg", "Missing Values", "Imputed missing weight with category median", nw)
    clean["Products"] = prod

    # 5. Order_Items (recompute blanked line_total_usd mathematically!)
    oi = clean["Order_Items"]
    blt = int(oi["line_total_usd"].isna().sum())
    oi["line_total_usd"] = (oi["gross_line_amount_usd"] - oi["discount_amount_usd"]).round(2)
    log_action("Order_Items", "line_total_usd", "Missing Calculated Field", "Recomputed exact gross_line_amount_usd - discount_amount_usd", blt)
    clean["Order_Items"] = oi

    # 6. Orders
    ords = clean["Orders"]
    status_map = {
        "delivered": "Delivered",
        "shipped": "Shipped",
        "processing": "Processing",
        "cancelled": "Cancelled",
        "returned": "Returned",
        "partially returned": "Partially Returned",
    }
    sb = ords["order_status"].astype(str)
    ords["order_status"] = sb.str.strip().str.lower().map(status_map).fillna(sb.str.strip())
    log_action("Orders", "order_status", "Casing / Whitespace", "Trimmed and standardized canonical order status", int((sb != ords["order_status"]).sum()))

    # Missing shipping_city -> lookup from cleaned Customers.city
    cust_city_map = clean["Customers"].set_index("customer_id")["city"].to_dict()
    nsc = int(ords["shipping_city"].isna().sum())
    ords.loc[ords["shipping_city"].isna(), "shipping_city"] = ords.loc[ords["shipping_city"].isna(), "customer_id"].map(cust_city_map)
    log_action("Orders", "shipping_city", "Missing Values", "Imputed from Customers.city via customer_id lookup", nsc)

    # Missing sales_channel -> global mode
    nch = int(ords["sales_channel"].isna().sum())
    mode_ch = str(ords["sales_channel"].mode().iloc[0])
    ords["sales_channel"] = ords["sales_channel"].fillna(mode_ch)
    log_action("Orders", "sales_channel", "Missing Values", f"Imputed with modal channel ('{mode_ch}')", nch)

    # Recompute blanked order_total_usd mathematically!
    btot = int(ords["order_total_usd"].isna().sum())
    ords["order_total_usd"] = (ords["net_subtotal_usd"] + ords["shipping_fee_usd"] + ords["tax_amount_usd"]).round(2)
    log_action("Orders", "order_total_usd", "Missing Calculated Field", "Recomputed exact net_subtotal + shipping_fee + tax_amount", btot)
    clean["Orders"] = ords

    # 7. Payments
    pay = clean["Payments"]
    pm_map = {m.lower(): m for m in [
        "Credit Card - Visa", "Credit Card - Mastercard", "PayPal",
        "Apple Pay", "Debit Card", "Google Pay",
        "Buy Now Pay Later (Klarna)", "Bank Transfer",
    ]}
    pb = pay["payment_method"].astype(str)
    pay["payment_method"] = pb.str.strip().str.lower().map(pm_map).fillna(pb.str.strip())
    log_action("Payments", "payment_method", "Casing / Whitespace", "Trimmed and standardized canonical payment method", int((pb != pay["payment_method"]).sum()))
    log_action("Payments", "transaction_ref", "Missing Values", "Preserved honest NULLs (missing external gateway ref)", int(pay["transaction_ref"].isna().sum()))
    clean["Payments"] = pay

    # 8. Returns
    ret = clean["Returns"]
    n_ic = int(ret["item_condition"].isna().sum())
    ret["item_condition"] = ret["item_condition"].fillna("Not Inspected")
    log_action("Returns", "item_condition", "Missing Values", "Standardized NULL to 'Not Inspected'", n_ic)

    n_cc = int(ret["customer_comment"].isna().sum())
    ret["customer_comment"] = ret["customer_comment"].fillna("No comment provided")
    log_action("Returns", "customer_comment", "Missing Values", "Standardized NULL to 'No comment provided' for NLP pipelines", n_cc)
    clean["Returns"] = ret

    # 9. Marketing (recompute blanked impressions from clicks / (ctr_pct/100))
    mkt = clean["Marketing"]
    n_imp = int(mkt["impressions"].isna().sum())
    imp_mask = mkt["impressions"].isna()
    mkt.loc[imp_mask, "impressions"] = (mkt.loc[imp_mask, "clicks"] / (mkt.loc[imp_mask, "ctr_pct"] / 100.0)).round().astype("Int64")
    mkt["impressions"] = mkt["impressions"].astype(int)
    log_action("Marketing", "impressions", "Missing Calculated Field", "Recomputed exact clicks / (ctr_pct / 100)", n_imp)
    clean["Marketing"] = mkt

    # 10. Inventory
    inv = clean["Inventory"]
    log_action("Inventory", "last_restock_date", "Missing Values", "Preserved honest NULLs (missing historical receipt date)", int(inv["last_restock_date"].isna().sum()))
    clean["Inventory"] = inv

    # Write cleaned CSVs (overwrite with authentically cleaned outputs from raw!)
    for name, fname in TABLE_FILES:
        clean[name].to_csv(CLEAN_CSV_DIR / fname, index=False, encoding="utf-8")

    dq_log = pd.DataFrame(logs)
    dq_log.to_csv(CLEAN_CSV_DIR / "data_quality_log.csv", index=False, encoding="utf-8")
    dd_df.to_csv(CLEAN_CSV_DIR / "data_dictionary.csv", index=False, encoding="utf-8")

    # Reload raw cleanly as typed DataFrames for nice Excel formatting
    raw_typed: Dict[str, pd.DataFrame] = {}
    for name, fname in TABLE_FILES:
        raw_typed[name] = pd.read_csv(RAW_CSV_DIR / fname, keep_default_na=True)

    return raw_typed, clean, dd_df, dq_log


# ---------------------------------------------------------------------------
# EXCEL 365 WORKBOOK WRITER
# ---------------------------------------------------------------------------
def write_df_sheet(
    wb: xlsxwriter.Workbook,
    sheet_name: str,
    df: pd.DataFrame,
    fmts: Dict[str, Any],
    tab_color: str = "#2E6B9E",
) -> None:
    ws = wb.add_worksheet(sheet_name)
    ws.set_tab_color(tab_color)
    ws.hide_gridlines(0)
    ws.freeze_panes(1, 0)

    n_rows, n_cols = df.shape
    cols = list(df.columns)

    # Header row
    ws.set_row(0, 22)
    for c_idx, col in enumerate(cols):
        ws.write(0, c_idx, col, fmts["header"])

    # Determine column formats & widths
    col_fmt_keys = []
    for col in cols:
        if col in CURRENCY_COLS:
            col_fmt_keys.append("currency")
        elif col in PCT_COLS:
            col_fmt_keys.append("pct")
        elif col in PCT_100_COLS:
            col_fmt_keys.append("dec2")
        elif col in INT_COLS:
            col_fmt_keys.append("int")
        elif col in ("roas", "weight_kg"):
            col_fmt_keys.append("dec2")
        elif col == "rating_avg":
            col_fmt_keys.append("dec1")
        else:
            col_fmt_keys.append("text")

    # Set sensible column widths based on header & sample of first 250 rows
    sample_df = df.head(250)
    for c_idx, col in enumerate(cols):
        max_len = len(str(col)) + 3
        vals = sample_df[col].dropna().astype(str)
        if len(vals) > 0:
            max_len = max(max_len, int(vals.str.len().max()) + 2)
        width = min(max(max_len, 11), 42)
        if col in ("customer_comment", "description", "campaign_name", "product_name"):
            width = min(max(width, 28), 48)
        ws.set_column(c_idx, c_idx, width)

    # Write data rows cleanly (handle NaN/None/numpy scalars)
    col_formats = [fmts[k] for k in col_fmt_keys]
    values = df.to_numpy(dtype=object)
    for r_idx in range(n_rows):
        row = values[r_idx]
        for c_idx in range(n_cols):
            val = row[c_idx]
            if val is None or (isinstance(val, float) and math.isnan(val)):
                continue
            if isinstance(val, (np.floating, float)):
                if math.isfinite(float(val)):
                    ws.write_number(r_idx + 1, c_idx, float(val), col_formats[c_idx])
            elif isinstance(val, (np.integer, int)) and not isinstance(val, bool):
                ws.write_number(r_idx + 1, c_idx, int(val), col_formats[c_idx])
            else:
                sval = str(val)
                if sval == "" or sval.lower() == "nan":
                    continue
                ws.write_string(r_idx + 1, c_idx, sval, col_formats[c_idx])

    # AutoFilter & Excel Table style for Excel 365 usability (Table names unique & alphanumeric)
    tbl_name = f"tbl_{sheet_name}"
    ws.add_table(
        0, 0, n_rows, n_cols - 1,
        {
            "name": tbl_name,
            "style": "Table Style Medium 2",
            "autofilter": True,
            "columns": [{"header": col, "header_format": fmts["header"]} for col in cols],
        },
    )


def build_workbook(
    out_path: Path,
    version_label: str,
    tables: Dict[str, pd.DataFrame],
    dd_df: pd.DataFrame,
    dq_log: pd.DataFrame | None = None,
) -> None:
    print(f"Writing {out_path.name} ...")
    wb = xlsxwriter.Workbook(str(out_path), {"nan_inf_to_errors": False, "strings_to_urls": False})

    # Shared executive palette
    fmts = {
        "title": wb.add_format({
            "bold": True, "font_size": 18, "font_color": "#FFFFFF",
            "bg_color": "#1B365D", "align": "left", "valign": "vcenter", "indent": 1,
        }),
        "subtitle": wb.add_format({
            "italic": True, "font_size": 10, "font_color": "#E2E8F0",
            "bg_color": "#1B365D", "align": "left", "valign": "vcenter", "indent": 1,
        }),
        "disclaimer": wb.add_format({
            "bold": True, "font_size": 10, "font_color": "#7A4F01",
            "bg_color": "#FFF3CD", "border": 1, "border_color": "#E6C200",
            "text_wrap": True, "valign": "vcenter", "align": "left", "indent": 1,
        }),
        "sec_hdr": wb.add_format({
            "bold": True, "font_size": 11, "font_color": "#FFFFFF",
            "bg_color": "#2E6B9E", "align": "left", "valign": "vcenter", "indent": 1,
        }),
        "tbl_hdr": wb.add_format({
            "bold": True, "font_size": 10, "font_color": "#FFFFFF",
            "bg_color": "#1B365D", "border": 1, "border_color": "#CBD5E1",
            "align": "left", "valign": "vcenter",
        }),
        "header": wb.add_format({
            "bold": True, "font_size": 10, "font_color": "#FFFFFF",
            "bg_color": "#1B365D", "align": "left", "valign": "vcenter",
        }),
        "text": wb.add_format({"font_size": 9.5, "font_name": "Calibri", "valign": "vcenter"}),
        "cell": wb.add_format({"font_size": 10, "border": 1, "border_color": "#E2E8F0", "valign": "vcenter"}),
        "cell_bold": wb.add_format({"font_size": 10, "bold": True, "border": 1, "border_color": "#E2E8F0", "valign": "vcenter", "bg_color": "#F1F5F9"}),
        "cell_int": wb.add_format({"font_size": 10, "num_format": "#,##0", "border": 1, "border_color": "#E2E8F0", "valign": "vcenter"}),
        "cell_curr": wb.add_format({"font_size": 10, "num_format": "$#,##0.00", "border": 1, "border_color": "#E2E8F0", "valign": "vcenter"}),
        "cell_pct": wb.add_format({"font_size": 10, "num_format": "0.0%", "border": 1, "border_color": "#E2E8F0", "valign": "vcenter"}),
        "kpi_lbl": wb.add_format({"font_size": 9, "font_color": "#475569", "bg_color": "#F8FAFC", "top": 1, "left": 1, "right": 1, "border_color": "#CBD5E1", "align": "center", "valign": "vcenter"}),
        "kpi_val_curr": wb.add_format({"font_size": 14, "bold": True, "font_color": "#1B365D", "bg_color": "#F8FAFC", "num_format": "$#,##0", "bottom": 1, "left": 1, "right": 1, "border_color": "#CBD5E1", "align": "center", "valign": "vcenter"}),
        "kpi_val_int": wb.add_format({"font_size": 14, "bold": True, "font_color": "#1B365D", "bg_color": "#F8FAFC", "num_format": "#,##0", "bottom": 1, "left": 1, "right": 1, "border_color": "#CBD5E1", "align": "center", "valign": "vcenter"}),
        "kpi_val_pct": wb.add_format({"font_size": 14, "bold": True, "font_color": "#1B365D", "bg_color": "#F8FAFC", "num_format": "0.0%", "bottom": 1, "left": 1, "right": 1, "border_color": "#CBD5E1", "align": "center", "valign": "vcenter"}),
        "currency": wb.add_format({"font_size": 9.5, "num_format": "$#,##0.00"}),
        "pct": wb.add_format({"font_size": 9.5, "num_format": "0.0%"}),
        "dec1": wb.add_format({"font_size": 9.5, "num_format": "0.0"}),
        "dec2": wb.add_format({"font_size": 9.5, "num_format": "0.00"}),
        "int": wb.add_format({"font_size": 9.5, "num_format": "#,##0"}),
    }

    # --- OVERVIEW TAB ---
    ov = wb.add_worksheet("Overview")
    ov.set_tab_color("#1B365D")
    ov.hide_gridlines(2)
    ov.set_column(0, 0, 3)
    ov.set_column(1, 1, 24)
    ov.set_column(2, 2, 16)
    ov.set_column(3, 3, 14)
    ov.set_column(4, 4, 24)
    ov.set_column(5, 5, 18)
    ov.set_column(6, 6, 46)

    ov.set_row(1, 34)
    ov.merge_range(1, 1, 1, 6, f"GlobalShop Online — E-Commerce Analytics Dataset ({version_label})", fmts["title"])
    ov.set_row(2, 20)
    ov.merge_range(2, 1, 2, 6, "Portfolio-Grade Synthetic Relational Dataset  |  Excel 365 • Python Pandas • MySQL • Power BI • LLM Ready", fmts["subtitle"])

    ov.set_row(4, 34)
    ov.merge_range(
        4, 1, 4, 6,
        "IMPORTANT NOTICE — SYNTHETIC DATA: This dataset is 100% synthetically generated for portfolio, educational, and "
        "analytics demonstrations. It does NOT contain any real customer, employee, payment, or company data. "
        "All email addresses use RFC 2606 reserved domains (@example.com / .org / .net).",
        fmts["disclaimer"],
    )

    # KPI Cards Row (live Excel formulas!)
    ov.set_row(6, 20)
    ov.merge_range(6, 1, 6, 6, "EXECUTIVE KPI SNAPSHOT (LIVE EXCEL FORMULAS)", fmts["sec_hdr"])
    ov.set_row(7, 18)
    ov.set_row(8, 28)

    kpis = [
        (1, "Total Orders (Unique/Rows)", '=COUNTA(Orders!A2:A25000)', "kpi_val_int"),
        (2, "Order Line Items", '=COUNTA(Order_Items!A2:A60000)', "kpi_val_int"),
        (3, "Customers", '=COUNTA(Customers!A2:A6000)', "kpi_val_int"),
        (4, "Gross Merch. Subtotal", '=SUM(Orders!O2:O25000)', "kpi_val_curr"),
        (5, "Net Collected Cash", '=SUM(Payments!L2:L25000)', "kpi_val_curr"),
        (6, "Marketing Spend", '=SUM(Marketing!I2:I1000)', "kpi_val_curr"),
    ]
    for col, lbl, formula, vfmt in kpis:
        ov.write(7, col, lbl, fmts["kpi_lbl"])
        ov.write_formula(8, col, formula, fmts[vfmt])

    # Dataset Metadata Block
    ov.set_row(10, 20)
    ov.merge_range(10, 1, 10, 6, "DATASET METADATA", fmts["sec_hdr"])
    meta_rows = [
        ("Business Name", "GlobalShop Online (Fictional)"),
        ("Version", version_label),
        ("Transaction Date Range", "2024-01-01 to 2025-12-31 (2 Full Calendar Years)"),
        ("Primary Currency", "USD (local currency codes provided on Countries & Payments)"),
        ("Generated Timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("Data Classification", "Synthetic / Public Portfolio Demonstration"),
        ("Reproducibility", "Generated with Python seed=42 (generate_dataset.py)"),
    ]
    for i, (k, v) in enumerate(meta_rows):
        r = 11 + i
        ov.set_row(r, 19)
        ov.write(r, 1, k, fmts["cell_bold"])
        ov.merge_range(r, 2, r, 6, v, fmts["cell"])

    # Sheet Inventory Table
    start_inv = 19
    ov.set_row(start_inv, 20)
    ov.merge_range(start_inv, 1, start_inv, 6, "WORKBOOK SHEETS & RELATIONAL SUMMARY", fmts["sec_hdr"])
    hdrs = ["Sheet Name", "Rows", "Columns", "Primary Key", "Key Foreign Keys", "Business Purpose"]
    ov.set_row(start_inv + 1, 21)
    for idx, h in enumerate(hdrs):
        ov.write(start_inv + 1, 1 + idx, h, fmts["tbl_hdr"])

    sheet_meta = [
        ("Customers", "customer_id", "country_code", "Customer demographics, acquisition channel, RFM segment & loyalty"),
        ("Products", "product_id", "None (Dimension)", "500-SKU catalog across 8 categories with cost, price & margin"),
        ("Orders", "order_id", "customer_id, country_code, campaign_id", "Order headers, status, dates, discounts, tax, shipping & profit"),
        ("Order_Items", "order_item_id", "order_id, product_id", "Line-item quantities, prices, discounts, COGS & return flag"),
        ("Payments", "payment_id", "order_id, customer_id", "1:1 payment ledger, methods, fees, refunds & net collected cash"),
        ("Returns", "return_id", "order_id, order_item_id, product_id", "Line-item returns, reasons, condition & LLM-ready comments"),
        ("Marketing", "campaign_id", "target_country_code", "Monthly multi-channel ad campaigns, spend, CTR, CPC, CPA & ROAS"),
        ("Inventory", "inventory_id", "product_id", "Stock on hand, reserved, reorder levels across 3 warehouses"),
        ("Countries", "country_code", "None (Dimension)", "25 global markets with VAT rate, shipping zone & thresholds"),
    ]
    for i, (sname, pk, fks, desc) in enumerate(sheet_meta):
        r = start_inv + 2 + i
        ov.set_row(r, 19)
        df = tables[sname]
        ov.write_url(r, 1, f"internal:'{sname}'!A1", string=sname, cell_format=fmts["cell_bold"])
        ov.write_number(r, 2, len(df), fmts["cell_int"])
        ov.write_number(r, 3, len(df.columns), fmts["cell_int"])
        ov.write(r, 4, pk, fmts["cell"])
        ov.write(r, 5, fks, fmts["cell"])
        ov.write(r, 6, desc, fmts["cell"])

    # Quick guide row for Data_Dictionary & Data_Quality_Log
    extra_r = start_inv + 2 + len(sheet_meta)
    ov.set_row(extra_r, 19)
    ov.write_url(extra_r, 1, "internal:'Data_Dictionary'!A1", string="Data_Dictionary", cell_format=fmts["cell_bold"])
    ov.write_number(extra_r, 2, len(dd_df), fmts["cell_int"])
    ov.write_number(extra_r, 3, len(dd_df.columns), fmts["cell_int"])
    ov.write(extra_r, 4, "table + column", fmts["cell"])
    ov.write(extra_r, 5, "Metadata", fmts["cell"])
    ov.write(extra_r, 6, "Complete column definitions, types, constraints & examples", fmts["cell"])

    if dq_log is not None:
        r2 = extra_r + 1
        ov.set_row(r2, 19)
        ov.write_url(r2, 1, "internal:'Data_Quality_Log'!A1", string="Data_Quality_Log", cell_format=fmts["cell_bold"])
        ov.write_number(r2, 2, len(dq_log), fmts["cell_int"])
        ov.write_number(r2, 3, len(dq_log.columns), fmts["cell_int"])
        ov.write(r2, 4, "Audit Log", fmts["cell"])
        ov.write(r2, 5, "Raw -> Cleaned", fmts["cell"])
        ov.write(r2, 6, "Full audit trail of every deduplication, fix & imputation", fmts["cell"])

    # --- 9 DATA SHEETS ---
    tab_colors = {
        "Customers": "#2E6B9E", "Products": "#3B82A6", "Orders": "#0F766E",
        "Order_Items": "#14B8A6", "Payments": "#1D4ED8", "Returns": "#B45309",
        "Marketing": "#7C3AED", "Inventory": "#4338CA", "Countries": "#475569",
    }
    for sname, _ in TABLE_FILES:
        write_df_sheet(wb, sname, tables[sname], fmts, tab_color=tab_colors[sname])

    # --- DATA DICTIONARY ---
    write_df_sheet(wb, "Data_Dictionary", dd_df, fmts, tab_color="#334155")

    # --- DATA QUALITY LOG (Cleaned only) ---
    if dq_log is not None:
        write_df_sheet(wb, "Data_Quality_Log", dq_log, fmts, tab_color="#059669")

    wb.close()
    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"  -> Created {out_path} ({size_mb:.2f} MB)")


def main() -> None:
    EXCEL_DIR.mkdir(parents=True, exist_ok=True)
    CLEAN_CSV_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/3] Running Senior Data Engineer cleaning pipeline on data/csv_raw/ ...")
    raw_tables, clean_tables, dd_df, dq_log = clean_all_tables()
    print(f"  -> Logged {len(dq_log)} cleaning/audit actions.")
    print(f"  -> Total rows affected across cleaning actions: {int(dq_log['rows_affected'].sum()):,}")

    print("\n[2/3] Exporting RAW Excel 365 workbook...")
    build_workbook(
        EXCEL_DIR / "GlobalShop_Online_Raw.xlsx",
        "RAW — With Injected Quality Issues",
        raw_tables,
        dd_df,
        dq_log=None,
    )

    print("\n[3/3] Exporting CLEANED Excel 365 workbook...")
    build_workbook(
        EXCEL_DIR / "GlobalShop_Online_Cleaned.xlsx",
        "CLEANED — Analytics Ready",
        clean_tables,
        dd_df,
        dq_log=dq_log,
    )

    print("\nAll CSV and Excel exports complete!")


if __name__ == "__main__":
    main()

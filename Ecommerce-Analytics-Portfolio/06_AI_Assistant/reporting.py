"""
GlobalShop Online — Automated Reporting & Power BI Export Module
File: 06_AI_Assistant/reporting.py

Generates verified Daily, Weekly, and Monthly executive summaries in Markdown
and exports analytics-ready CSVs into `06_AI_Assistant/powerbi_exports/`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import pandas as pd

from analytics_engine import AnalyticsEngine
from config import EXPORT_DIR
from db_connector import ReadOnlyDatabase


def generate_period_summary(db: ReadOnlyDatabase, period: str = "monthly") -> tuple[str, pd.DataFrame]:
    """
    period: 'daily' (last 14 days), 'weekly' (last 8 weeks), or 'monthly' (last 12 months).
    """
    p = period.lower()
    if p == "daily":
        sql = """
            SELECT o.order_date AS period,
                   COUNT(DISTINCT o.order_id) AS valid_orders,
                   COUNT(DISTINCT o.customer_id) AS active_buyers,
                   ROUND(SUM(oi.line_total_usd), 2) AS net_kept_rev_usd,
                   ROUND(SUM(oi.line_profit_usd), 2) AS gross_profit_usd
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            WHERE o.order_status <> 'Cancelled' AND oi.is_returned = 'No'
            GROUP BY o.order_date
            ORDER BY o.order_date DESC
            LIMIT 14
        """
    elif p == "weekly":
        sql = """
            SELECT STRFTIME('%Y-W%W', o.order_date) AS period,
                   COUNT(DISTINCT o.order_id) AS valid_orders,
                   COUNT(DISTINCT o.customer_id) AS active_buyers,
                   ROUND(SUM(oi.line_total_usd), 2) AS net_kept_rev_usd,
                   ROUND(SUM(oi.line_profit_usd), 2) AS gross_profit_usd
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            WHERE o.order_status <> 'Cancelled' AND oi.is_returned = 'No'
            GROUP BY period
            ORDER BY period DESC
            LIMIT 8
        """
    else:
        p = "monthly"
        sql = """
            SELECT SUBSTR(o.order_date, 1, 7) AS period,
                   COUNT(DISTINCT o.order_id) AS valid_orders,
                   COUNT(DISTINCT o.customer_id) AS active_buyers,
                   ROUND(SUM(oi.line_total_usd), 2) AS net_kept_rev_usd,
                   ROUND(SUM(oi.line_profit_usd), 2) AS gross_profit_usd
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            WHERE o.order_status <> 'Cancelled' AND oi.is_returned = 'No'
            GROUP BY period
            ORDER BY period DESC
            LIMIT 12
        """

    df = db.execute_readonly(sql)
    df["aov_usd"] = (df["net_kept_rev_usd"] / df["valid_orders"]).round(2)
    df["margin_pct"] = (df["gross_profit_usd"] / df["net_kept_rev_usd"] * 100).round(2)

    latest = df.iloc[0]
    prev = df.iloc[1] if len(df) > 1 else None
    delta_txt = ""
    if prev is not None and float(prev["net_kept_rev_usd"]) > 0:
        pct = (float(latest["net_kept_rev_usd"]) - float(prev["net_kept_rev_usd"])) / float(prev["net_kept_rev_usd"]) * 100
        delta_txt = f" ({pct:+.1f}% vs. `{prev['period']}`)"

    md = (
        f"# GlobalShop Online — {p.title()} Executive Report\n\n"
        f"> **SYNTHETIC DATA NOTICE:** Generated from verified read-only queries (`{db.dialect}`).\n\n"
        f"## Observed Facts (Latest Period: `{latest['period']}`)\n"
        f"- **Net Kept Revenue:** `${latest['net_kept_rev_usd']:,.2f}`{delta_txt}\n"
        f"- **Gross Profit:** `${latest['gross_profit_usd']:,.2f}` (`{latest['margin_pct']:.2f}%` margin)\n"
        f"- **Valid Orders:** `{int(latest['valid_orders']):,}` | **Active Buyers:** `{int(latest['active_buyers']):,}`\n"
        f"- **Average Order Value (Kept):** `${latest['aov_usd']:,.2f}`\n\n"
        f"## Historical Window\n"
        f"```text\n{df.to_string(index=False)}\n```\n"
    )
    return md, df


def export_powerbi_bundle(db: ReadOnlyDatabase, out_dir: Path = EXPORT_DIR) -> Dict[str, Path]:
    """Exports validated analytical outputs + automated reports for Power BI Import/Refresh."""
    out_dir.mkdir(parents=True, exist_ok=True)
    engine = AnalyticsEngine(db)
    saved: Dict[str, Path] = {}

    for period in ("daily", "weekly", "monthly"):
        md, df = generate_period_summary(db, period)
        csv_p = out_dir / f"report_{period}_summary.csv"
        md_p = out_dir / f"report_{period}_summary.md"
        df.to_csv(csv_p, index=False, encoding="utf-8")
        md_p.write_text(md, encoding="utf-8")
        saved[f"{period}_csv"] = csv_p
        saved[f"{period}_md"] = md_p

    rfm = engine.get_rfm_customer_intelligence()
    rfm_p = out_dir / "rfm_customer_intelligence.csv"
    rfm.to_csv(rfm_p, index=False, encoding="utf-8")
    saved["rfm_csv"] = rfm_p

    diag = engine.diagnose_revenue_change()
    diag_p = out_dir / "revenue_decline_diagnostic.md"
    diag_p.write_text(diag.to_markdown(), encoding="utf-8")
    saved["diag_md"] = diag_p

    plan = engine.executive_action_plan()
    plan_p = out_dir / "executive_action_plan.md"
    plan_p.write_text(plan.to_markdown(), encoding="utf-8")
    saved["plan_md"] = plan_p

    return saved

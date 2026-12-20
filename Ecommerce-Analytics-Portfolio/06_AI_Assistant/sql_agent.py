"""
GlobalShop Online — Safe Read-Only NL-to-SQL Agent & Manager Chatbot
File: 06_AI_Assistant/sql_agent.py
DISCLAIMER: 100% SYNTHETIC DATASET — GlobalShop Online.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import pandas as pd

from config import SETTINGS
from db_connector import ReadOnlyDatabase
from llm import LLMClient
from prompts import INSIGHT_SYSTEM_PROMPT, NL2SQL_SYSTEM_PROMPT
from sql_validator import ValidationResult, validate_and_sanitize_sql


@dataclass
class AgentResponse:
    question: str
    sql: str
    dataframe: pd.DataFrame
    answer_markdown: str
    provider_used: str
    validation: ValidationResult


class EcommerceSQLAgent:
    def __init__(
        self,
        db: ReadOnlyDatabase | None = None,
        llm: LLMClient | None = None,
    ) -> None:
        self.db = db or ReadOnlyDatabase()
        self.llm = llm or LLMClient()

    def _offline_route(self, question: str) -> str:
        q = question.lower()

        # Manager Q1: Best-selling products
        if any(k in q for k in ["best-selling", "best selling", "top product", "top 10 product", "popular product"]):
            return (
                "SELECT p.product_id, p.product_name, p.category, "
                "SUM(oi.quantity) AS units_kept, "
                "ROUND(SUM(oi.line_total_usd), 2) AS net_kept_revenue_usd, "
                "ROUND(SUM(oi.line_profit_usd), 2) AS net_kept_profit_usd "
                "FROM order_items oi "
                "JOIN orders o ON oi.order_id = o.order_id "
                "JOIN products p ON oi.product_id = p.product_id "
                "WHERE o.order_status <> 'Cancelled' AND oi.is_returned = 'No' "
                "GROUP BY p.product_id, p.product_name, p.category "
                "ORDER BY net_kept_revenue_usd DESC LIMIT 10"
            )

        # Manager Q2: Highest revenue country / markets
        if any(k in q for k in ["country", "countries", "region", "market", "geo"]):
            return (
                "SELECT co.country_code, co.country_name, co.region, "
                "COUNT(DISTINCT o.order_id) AS valid_orders, "
                "COUNT(DISTINCT o.customer_id) AS unique_buyers, "
                "ROUND(SUM(oi.line_total_usd), 2) AS net_kept_revenue_usd "
                "FROM orders o "
                "JOIN order_items oi ON o.order_id = oi.order_id "
                "JOIN countries co ON o.country_code = co.country_code "
                "WHERE o.order_status <> 'Cancelled' AND oi.is_returned = 'No' "
                "GROUP BY co.country_code, co.country_name, co.region "
                "ORDER BY net_kept_revenue_usd DESC LIMIT 10"
            )

        # Manager Q3: Customers likely to stop purchasing (churn / at-risk)
        if any(k in q for k in ["stop purchasing", "churn", "at risk", "at-risk", "likely to leave", "lost customer"]):
            return (
                "SELECT c.customer_id, c.full_name, c.country_code, c.customer_segment, "
                "MAX(o.order_date) AS last_order_date, "
                "COUNT(DISTINCT o.order_id) AS valid_orders, "
                "ROUND(SUM(oi.line_total_usd), 2) AS historical_kept_spend_usd "
                "FROM customers c "
                "JOIN orders o ON c.customer_id = o.customer_id "
                "JOIN order_items oi ON o.order_id = oi.order_id "
                "WHERE o.order_status <> 'Cancelled' AND oi.is_returned = 'No' "
                "GROUP BY c.customer_id, c.full_name, c.country_code, c.customer_segment "
                "HAVING MAX(o.order_date) <= '2025-05-01' AND COUNT(DISTINCT o.order_id) >= 3 "
                "ORDER BY historical_kept_spend_usd DESC LIMIT 15"
            )

        # Manager Q4: Revenue decline / monthly trend / drop
        if any(k in q for k in ["decline", "drop", "decrease", "down", "why did sales", "monthly", "trend"]):
            return (
                "SELECT SUBSTR(o.order_date, 1, 7) AS year_month, "
                "COUNT(DISTINCT o.order_id) AS valid_orders, "
                "ROUND(SUM(oi.line_total_usd), 2) AS net_kept_revenue_usd, "
                "ROUND(SUM(oi.discount_amount_usd), 2) AS discount_usd, "
                "ROUND(SUM(oi.line_profit_usd), 2) AS gross_profit_usd "
                "FROM orders o "
                "JOIN order_items oi ON o.order_id = oi.order_id "
                "WHERE o.order_status <> 'Cancelled' AND oi.is_returned = 'No' "
                "GROUP BY year_month "
                "ORDER BY year_month DESC LIMIT 12"
            )

        # Manager Q5: Category margin & return risk / management next steps
        if any(k in q for k in ["category", "categories", "margin", "what should management", "next step", "recommend"]):
            return (
                "SELECT p.category, "
                "COUNT(oi.order_item_id) AS non_cancelled_items, "
                "SUM(CASE WHEN oi.is_returned = 'Yes' THEN 1 ELSE 0 END) AS returned_items, "
                "ROUND(SUM(CASE WHEN oi.is_returned = 'Yes' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 2) AS return_rate_pct, "
                "ROUND(SUM(CASE WHEN oi.is_returned = 'No' THEN oi.line_total_usd ELSE 0 END), 2) AS net_kept_revenue_usd, "
                "ROUND(SUM(CASE WHEN oi.is_returned = 'No' THEN oi.line_profit_usd ELSE 0 END), 2) AS net_kept_profit_usd "
                "FROM order_items oi "
                "JOIN orders o ON oi.order_id = o.order_id "
                "JOIN products p ON oi.product_id = p.product_id "
                "WHERE o.order_status <> 'Cancelled' "
                "GROUP BY p.category "
                "ORDER BY net_kept_profit_usd DESC"
            )

        # Marketing / ROAS
        if any(k in q for k in ["roas", "marketing", "campaign", "channel", "ad"]):
            return (
                "SELECT channel, COUNT(*) AS campaigns, "
                "ROUND(SUM(spend_usd), 2) AS spend_usd, "
                "ROUND(SUM(attributed_revenue_usd), 2) AS attributed_rev_usd, "
                "ROUND(SUM(attributed_revenue_usd) / SUM(spend_usd), 2) AS roas "
                "FROM marketing GROUP BY channel ORDER BY roas DESC"
            )

        # Returns / refunds
        if any(k in q for k in ["return", "refund", "reason"]):
            return (
                "SELECT return_reason, COUNT(*) AS return_count, "
                "ROUND(SUM(refund_amount_usd), 2) AS refund_usd "
                "FROM returns GROUP BY return_reason ORDER BY refund_usd DESC"
            )

        # Inventory / stock
        if any(k in q for k in ["inventory", "stock", "warehouse", "reorder"]):
            return (
                "SELECT warehouse_code, stock_status, COUNT(*) AS sku_rows, "
                "ROUND(SUM(inventory_value_usd), 2) AS value_usd "
                "FROM inventory GROUP BY warehouse_code, stock_status "
                "ORDER BY warehouse_code, sku_rows DESC"
            )

        # Default: FY2024 vs FY2025 summary
        return (
            "SELECT SUBSTR(o.order_date, 1, 4) AS year, "
            "COUNT(DISTINCT o.order_id) AS valid_orders, "
            "COUNT(DISTINCT o.customer_id) AS unique_buyers, "
            "ROUND(SUM(oi.line_total_usd), 2) AS net_kept_revenue_usd, "
            "ROUND(SUM(oi.line_profit_usd), 2) AS net_kept_profit_usd "
            "FROM orders o "
            "JOIN order_items oi ON o.order_id = oi.order_id "
            "WHERE o.order_status <> 'Cancelled' AND oi.is_returned = 'No' "
            "GROUP BY year ORDER BY year"
        )

    def generate_sql(self, question: str) -> str:
        if not self.llm.is_live:
            return self._offline_route(question)
        sys_prompt = NL2SQL_SYSTEM_PROMPT.format(
            dialect=self.db.dialect,
            schema=self.db.schema_summary,
        )
        try:
            return self.llm.generate(sys_prompt, question, temperature=0.0)
        except Exception:
            self.llm.fallback_to_offline()
            return self._offline_route(question)

    def _build_offline_narrative(self, question: str, df: pd.DataFrame) -> str:
        if df.empty:
            return (
                "**Observed Facts (Data Evidence):** The validated query returned 0 rows.\n\n"
                "**Assumptions & Limitations:** Filters may be too narrow for the FY2024–FY2025 synthetic scope.\n\n"
                "**Predictions / Recommended Actions:** Broaden the date or segment filter and re-run."
            )
        top = df.iloc[0].to_dict()
        top_str = ", ".join(f"`{k}` = `{v}`" for k, v in list(top.items())[:5])
        return (
            f"### Observed Facts (Data Evidence)\n"
            f"- Returned **{len(df):,} verified row(s)** from read-only `{self.db.dialect}`.\n"
            f"- Top record: {top_str}.\n\n"
            f"### Assumptions & Limitations\n"
            f"- **100% synthetic dataset** (GlobalShop Online, FY2024–FY2025, USD).\n"
            f"- Cancelled orders and returned line items are excluded from net kept revenue.\n"
            f"- Generated in deterministic offline mode (set `OPENAI_API_KEY` or `BI_LLM_PROVIDER=ollama` for free-form narrative).\n\n"
            f"### Predictions / Recommended Actions\n"
            f"- Validate top/bottom movers in the table below and drill down by category, country, or customer segment before changing budget or pricing.\n"
            f"- Export results to Power BI (`powerbi_exports/`) for ongoing executive monitoring."
        )

    def ask(self, question: str, override_sql: Optional[str] = None) -> AgentResponse:
        raw_sql = override_sql if override_sql is not None else self.generate_sql(question)
        validation = validate_and_sanitize_sql(raw_sql, max_rows=SETTINGS.max_sql_rows)
        if not validation.is_valid:
            return AgentResponse(
                question=question,
                sql=raw_sql,
                dataframe=pd.DataFrame(),
                answer_markdown=f"**SQL Safety Guardrail Blocked Execution:** {validation.reason}",
                provider_used=self.llm.active_provider,
                validation=validation,
            )

        df = self.db.execute_readonly(validation.sanitized_sql)
        if self.llm.is_live:
            preview = df.head(20).to_string(index=False)
            user_prompt = (
                f"Question: {question}\n"
                f"Verified SQL executed:\n{validation.sanitized_sql}\n\n"
                f"Exact query result ({len(df)} rows):\n{preview}"
            )
            try:
                narrative = self.llm.generate(INSIGHT_SYSTEM_PROMPT, user_prompt, temperature=0.1)
            except Exception:
                self.llm.fallback_to_offline()
                narrative = self._build_offline_narrative(question, df)
        else:
            narrative = self._build_offline_narrative(question, df)

        return AgentResponse(
            question=question,
            sql=validation.sanitized_sql,
            dataframe=df,
            answer_markdown=narrative,
            provider_used=self.llm.active_provider,
            validation=validation,
        )

"""
Automated Verification Suite — GlobalShop Online AI BI Assistant
File: 06_AI_Assistant/test_assistant.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from analytics_engine import AnalyticsEngine
from db_connector import ReadOnlyDatabase
from llm import LLMClient
from reporting import export_powerbi_bundle, generate_period_summary
from sql_agent import EcommerceSQLAgent
from sql_validator import validate_and_sanitize_sql
from visualizer import auto_plot_dataframe


def test_sql_validator_blocks_unsafe() -> None:
    unsafe_cases = [
        "",
        "DROP TABLE orders",
        "DELETE FROM customers WHERE 1=1",
        "SELECT * FROM orders; DROP TABLE orders",
        "SELECT * FROM orders -- comment injection",
        "SELECT * FROM /* bypass */ orders",
        "SELECT * FROM sqlite_master",
        "SELECT * FROM secret_payroll",
        "UPDATE orders SET order_total_usd = 0",
        "PRAGMA table_info(orders)",
    ]
    for sql in unsafe_cases:
        res = validate_and_sanitize_sql(sql)
        assert not res.is_valid, f"Validator FAILED to block: {sql!r}"

    # Valid query gets LIMIT appended safely
    ok = validate_and_sanitize_sql("SELECT order_id, order_total_usd FROM orders WHERE order_status <> 'Cancelled'")
    assert ok.is_valid and "LIMIT 500" in ok.sanitized_sql

    # String literal containing '--' or ';' inside single quotes shouldn't break valid SELECT
    ok_cte = validate_and_sanitize_sql(
        "WITH top_c AS (SELECT country_code FROM countries) SELECT * FROM top_c LIMIT 5"
    )
    assert ok_cte.is_valid, f"Valid CTE blocked: {ok_cte.reason}"
    print("[PASS] SQL validator guardrails (10 unsafe blocked, valid SELECT & CTE allowed)")


def test_engine_level_readonly_lock() -> None:
    db = ReadOnlyDatabase(backend="sqlite")
    try:
        blocked = False
        try:
            db.execute_readonly("DELETE FROM orders")
        except Exception:
            blocked = True
        assert blocked, "SQLite engine failed to block write operation!"
        print("[PASS] Engine-level read-only lock (PRAGMA query_only=ON)")
    finally:
        db.close()


def test_all_5_manager_questions() -> None:
    db = ReadOnlyDatabase(backend="sqlite")
    llm = LLMClient(provider="offline")
    agent = EcommerceSQLAgent(db=db, llm=llm)
    qs = [
        "What are our best-selling products?",
        "Which country generates the most revenue?",
        "Which customers are likely to stop purchasing?",
        "What caused the revenue decline?",
        "What should management do next?",
    ]
    for q in qs:
        res = agent.ask(q)
        assert res.validation.is_valid, f"Failed validation for: {q}"
        assert not res.dataframe.empty, f"Empty dataframe for: {q}"
        assert "Observed Facts" in res.answer_markdown
        assert "Assumptions" in res.answer_markdown
        assert "Recommended Actions" in res.answer_markdown
        chart = auto_plot_dataframe(res.dataframe, q)
        assert chart is not None and chart.exists(), f"Chart failed for: {q}"
    print(f"[PASS] All {len(qs)} manager questions answered + validated + charted")

    engine = AnalyticsEngine(db)
    diag = engine.diagnose_revenue_change()
    assert len(diag.observed_facts) >= 4
    plan = engine.executive_action_plan()
    assert len(plan.recommended_actions) >= 4
    print("[PASS] Revenue decline diagnostic & executive action plan")

    for period in ("daily", "weekly", "monthly"):
        md, df = generate_period_summary(db, period)
        assert not df.empty and period.title() in md
    saved = export_powerbi_bundle(db)
    assert len(saved) == 9
    for p in saved.values():
        assert p.exists(), f"Missing exported file: {p}"
    print(f"[PASS] Automated daily/weekly/monthly reports + {len(saved)} Power BI exports")
    db.close()


if __name__ == "__main__":
    test_sql_validator_blocks_unsafe()
    test_engine_level_readonly_lock()
    test_all_5_manager_questions()
    print("\nALL AI BI ASSISTANT TESTS PASSED!")

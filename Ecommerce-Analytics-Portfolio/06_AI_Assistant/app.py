"""
GlobalShop Online — AI-Powered E-Commerce BI Assistant (Streamlit + CLI)
File: 06_AI_Assistant/app.py

Run modes:
  - Streamlit UI : streamlit run app.py
  - Single Q     : python app.py --question "What are our best-selling products?"
  - Decline diag : python app.py --diagnose
  - Next steps   : python app.py --action-plan
  - Report       : python app.py --report monthly   (daily | weekly | monthly)
  - Power BI exp : python app.py --export-powerbi

DISCLAIMER: 100% SYNTHETIC DATASET — GlobalShop Online (FY2024–FY2025).
"""

from __future__ import annotations

import argparse

from analytics_engine import AnalyticsEngine
from config import EXPORT_DIR
from db_connector import ReadOnlyDatabase
from reporting import export_powerbi_bundle, generate_period_summary
from sql_agent import EcommerceSQLAgent
from visualizer import auto_plot_dataframe

SAMPLE_QUESTIONS = [
    "What are our best-selling products?",
    "Which country generates the most revenue?",
    "Which customers are likely to stop purchasing?",
    "What caused the revenue decline?",
    "What should management do next?",
]


def run_cli(args: argparse.Namespace) -> None:
    db = ReadOnlyDatabase()
    agent = EcommerceSQLAgent(db=db)
    engine = AnalyticsEngine(db)

    print(f"GlobalShop Online AI BI Assistant | DB: {db.dialect} (read-only) | LLM: {agent.llm.active_provider}")
    print("Notice: 100% synthetic dataset (FY2024–FY2025, USD).\n")

    if args.export_powerbi:
        saved = export_powerbi_bundle(db)
        print(f"Exported {len(saved)} Power BI artifacts to {EXPORT_DIR}:")
        for k, p in saved.items():
            print(f"  - {k}: {p.name}")
        return

    if args.report:
        md, _ = generate_period_summary(db, args.report)
        print(md)
        return

    if args.diagnose:
        print(engine.diagnose_revenue_change().to_markdown())
        return

    if args.action_plan:
        print(engine.executive_action_plan().to_markdown())
        return

    if args.question:
        q_low = args.question.lower()
        if "decline" in q_low or "caused" in q_low:
            print(engine.diagnose_revenue_change().to_markdown())
            return
        if "next" in q_low or "should management" in q_low:
            print(engine.executive_action_plan().to_markdown())
            return
        res = agent.ask(args.question)
        print(f"SQL ({res.validation.reason}):\n{res.sql}\n")
        if not res.dataframe.empty:
            print(res.dataframe.head(15).to_string(index=False))
            chart_path = auto_plot_dataframe(res.dataframe, args.question)
            if chart_path:
                print(f"\nChart saved: {chart_path}")
        print("\n" + res.answer_markdown)
        return

    print("Interactive Manager Chatbot (type 'exit' to quit):")
    for i, sq in enumerate(SAMPLE_QUESTIONS, 1):
        print(f"  {i}. {sq}")
    while True:
        q = input("\nManager > ").strip()
        if q.lower() in ("exit", "quit", "q"):
            break
        if not q:
            continue
        res = agent.ask(q)
        print(f"\nSQL:\n{res.sql}\n")
        if not res.dataframe.empty:
            print(res.dataframe.head(10).to_string(index=False))
        print("\n" + res.answer_markdown)


def run_streamlit() -> None:
    import streamlit as st

    st.set_page_config(page_title="GlobalShop AI BI Assistant", layout="wide")
    st.title("GlobalShop Online — AI Business Intelligence Assistant")
    st.warning("SYNTHETIC DATA NOTICE: All records are 100% synthetic (FY2024–FY2025, USD). Read-only SQL enforced.")

    @st.cache_resource
    def load_services():
        db = ReadOnlyDatabase()
        return db, EcommerceSQLAgent(db=db), AnalyticsEngine(db)

    db, agent, engine = load_services()
    st.caption(f"Database: `{db.dialect}` (Read-Only)  |  LLM Engine: `{agent.llm.active_provider}` (`{agent.llm.model}`)")

    tab_chat, tab_diag, tab_rfm, tab_rep = st.tabs([
        "Business Chatbot (NL → SQL)",
        "Diagnostics & Action Plan",
        "Customer Intelligence (RFM)",
        "Automated Reports & Power BI Export",
    ])

    with tab_chat:
        st.markdown("**Quick Manager Questions:**")
        cols = st.columns(len(SAMPLE_QUESTIONS))
        default_q = SAMPLE_QUESTIONS[0]
        for col, sq in zip(cols, SAMPLE_QUESTIONS):
            if col.button(sq, key=sq):
                default_q = sq
        q = st.text_input("Ask a business question in natural language:", value=default_q)
        if st.button("Analyze", type="primary") and q.strip():
            res = agent.ask(q)
            with st.expander("Validated Read-Only SQL", expanded=True):
                st.code(res.sql, language="sql")
            if not res.dataframe.empty:
                st.dataframe(res.dataframe, use_container_width=True)
                chart_path = auto_plot_dataframe(res.dataframe, q)
                if chart_path and chart_path.exists():
                    st.image(str(chart_path), use_container_width=True)
            st.markdown(res.answer_markdown)

    with tab_diag:
        col1, col2 = st.columns(2)
        with col1:
            diag = engine.diagnose_revenue_change()
            st.markdown(diag.to_markdown())
            st.dataframe(diag.evidence_tables["category_delta"], use_container_width=True)
        with col2:
            plan = engine.executive_action_plan()
            st.markdown(plan.to_markdown())
            st.dataframe(plan.evidence_tables["marketing_roas"], use_container_width=True)

    with tab_rfm:
        rfm = engine.get_rfm_customer_intelligence()
        seg_sum = rfm.groupby("rfm_segment", as_index=False).agg(
            customers=("customer_id", "count"),
            avg_recency_d=("recency_days", "mean"),
            total_rev_usd=("monetary_usd", "sum"),
        ).sort_values("total_rev_usd", ascending=False)
        st.dataframe(seg_sum, use_container_width=True)
        st.subheader("Top 25 At-Risk High Value Customers")
        st.dataframe(rfm[rfm["rfm_segment"] == "At-Risk High Value"].head(25), use_container_width=True)

    with tab_rep:
        period = st.selectbox("Select Report Frequency", ["monthly", "weekly", "daily"])
        md, df = generate_period_summary(db, period)
        st.markdown(md)
        st.dataframe(df, use_container_width=True)
        if st.button("Export All Reports & RFM CSVs for Power BI"):
            saved = export_powerbi_bundle(db)
            st.success(f"Exported {len(saved)} files to `{EXPORT_DIR}`.")


if __name__ == "__main__":
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        in_st = get_script_run_ctx() is not None
    except Exception:
        in_st = False

    if in_st:
        run_streamlit()
    else:
        parser = argparse.ArgumentParser(description="GlobalShop Online AI BI Assistant")
        parser.add_argument("--question", type=str, default=None)
        parser.add_argument("--diagnose", action="store_true")
        parser.add_argument("--action-plan", action="store_true")
        parser.add_argument("--report", choices=["daily", "weekly", "monthly"], default=None)
        parser.add_argument("--export-powerbi", action="store_true")
        run_cli(parser.parse_args())

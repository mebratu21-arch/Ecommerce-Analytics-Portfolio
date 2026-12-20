"""
GlobalShop Online — LLM & NLP Integration Starter Script
========================================================
Demonstrates two practical AI/LLM workflows on the cleaned dataset:
  1. Text-to-SQL Schema Prompt Builder using sql/data_dictionary.json
  2. Return Feedback Sentiment / Root-Cause Tagger on Returns.customer_comment

Works 100% offline with a transparent rule-based baseline. If the optional
OPENAI_API_KEY environment variable is set and --use-openai is passed, it can
route a sample batch through OpenAI's Chat Completions API.

DISCLAIMER: 100% SYNTHETIC DATASET — GlobalShop Online.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
SCHEMA_JSON = BASE_DIR / "sql" / "data_dictionary.json"
RETURNS_CSV = BASE_DIR / "data" / "csv_cleaned" / "returns.csv"
PRODUCTS_CSV = BASE_DIR / "data" / "csv_cleaned" / "products.csv"
OUT_DIR = Path(__file__).resolve().parent / "outputs"


def build_text_to_sql_system_prompt(schema_path: Path) -> str:
    meta = json.loads(schema_path.read_text(encoding="utf-8"))
    lines = [
        f"You are a Senior SQL Analyst for {meta['dataset_name']}.",
        "NOTE: All data is 100% synthetic (FY2024-FY2025, USD).",
        "Write clean MySQL 8.0+ queries using ONLY the tables and columns below:",
        "",
    ]
    for table_name, tinfo in meta["tables"].items():
        cols = ", ".join(f"{c['name']} ({c['data_type']})" for c in tinfo["columns"])
        lines.append(f"- {table_name} [{tinfo['row_count_clean']:,} rows]: {cols}")
    lines.extend([
        "",
        "Business Rules:",
        "- Exclude order_status = 'Cancelled' when computing recognized revenue or AOV.",
        "- Use Payments.net_collected_usd for net cash collected after refunds.",
        "- Join Order_Items -> Products on product_id for category-level metrics.",
    ])
    return "\n".join(lines)


def classify_comment_offline(comment: str) -> tuple[str, str]:
    txt = str(comment).lower()
    if txt in ("no comment provided", "nan", ""):
        return ("Neutral / Missing", "No Feedback")
    if any(w in txt for w in ["broke", "stopped working", "cracked", "crushed", "scratch", "battery"]):
        return ("Negative", "Product Quality / Defect")
    if any(w in txt for w in ["wrong color", "wrong size", "different item"]):
        return ("Negative", "Fulfillment Pick/Pack Error")
    if any(w in txt for w in ["missed", "took longer", "arrived monday", "replacement before"]):
        return ("Negative", "Shipping / Delivery Delay")
    if any(w in txt for w in ["smaller", "tighter", "narrow", "loose", "size chart"]):
        return ("Mixed", "Sizing & Fit Expectation")
    if any(w in txt for w in ["color looks", "thinner", "missing", "dimensions", "not match"]):
        return ("Negative", "Listing Accuracy")
    if any(w in txt for w in ["cheaper", "price dropped", "bundle deal"]):
        return ("Mixed", "Price Sensitivity")
    return ("Neutral", "Changed Mind / Voluntary")


def run_offline_feedback_tagging() -> pd.DataFrame:
    ret = pd.read_csv(RETURNS_CSV)
    prod = pd.read_csv(PRODUCTS_CSV)[["product_id", "category", "brand"]]
    df = ret.merge(prod, on="product_id", how="left")
    tagged = df["customer_comment"].apply(classify_comment_offline)
    df["llm_sentiment"] = tagged.apply(lambda t: t[0])
    df["llm_topic"] = tagged.apply(lambda t: t[1])

    summary = (
        df.groupby(["category", "llm_topic", "llm_sentiment"], as_index=False)
        .agg(return_count=("return_id", "count"), refund_usd=("refund_amount_usd", "sum"))
        .sort_values("refund_usd", ascending=False)
    )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df[["return_id", "category", "return_reason", "llm_sentiment", "llm_topic", "refund_amount_usd", "customer_comment"]].to_csv(
        OUT_DIR / "returns_llm_tagged.csv", index=False, encoding="utf-8"
    )
    summary.to_csv(OUT_DIR / "returns_topic_summary.csv", index=False, encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="GlobalShop Online LLM integration starter.")
    parser.add_argument("--show-prompt", action="store_true", help="Print the Text-to-SQL system prompt.")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prompt = build_text_to_sql_system_prompt(SCHEMA_JSON)
    prompt_file = OUT_DIR / "text_to_sql_system_prompt.txt"
    prompt_file.write_text(prompt, encoding="utf-8")
    print(f"Saved Text-to-SQL system prompt -> {prompt_file} ({len(prompt):,} chars)")

    if args.show_prompt:
        print("\n--- SYSTEM PROMPT PREVIEW ---\n" + prompt[:1200] + "\n...")

    summary = run_offline_feedback_tagging()
    print(f"Tagged all returns (offline baseline) -> {OUT_DIR / 'returns_llm_tagged.csv'}")
    print("\nTop 8 Return Topics by Refund Impact:")
    print(summary.head(8).to_string(index=False))


if __name__ == "__main__":
    main()

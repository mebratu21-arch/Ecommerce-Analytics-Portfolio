# GlobalShop Online — End-to-End E-Commerce Analytics Portfolio

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](Ecommerce-Analytics-Portfolio/04_Python/)
[![MySQL 9.3](https://img.shields.io/badge/MySQL-9.3-4479A1?logo=mysql&logoColor=white)](Ecommerce-Analytics-Portfolio/03_SQL/)
[![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20%26%20Star%20Schema-F2C811?logo=powerbi&logoColor=black)](Ecommerce-Analytics-Portfolio/05_PowerBI/)
[![Excel 365](https://img.shields.io/badge/Excel-365%20Dashboards-217346?logo=microsoftexcel&logoColor=white)](Ecommerce-Analytics-Portfolio/02_Excel/)
[![AI Assistant](https://img.shields.io/badge/AI%20BI%20Assistant-NL%E2%86%92SQL-7C3AED)](Ecommerce-Analytics-Portfolio/06_AI_Assistant/)

> **SYNTHETIC DATA NOTICE:** All **GlobalShop Online** datasets, reports, dashboards, SQL queries, and AI Assistant responses are **100% synthetically generated** for portfolio, educational, and BI demonstration purposes. No real customer, payment, or company data is included. All emails use RFC 2606 reserved domains (`@example.com`, `@example.org`, `@example.net`).

---

## Executive Highlights (FY2024–FY2025, Cleaned Dataset)

| KPI | Value |
|---|---:|
| FY2024 Net Kept Revenue | `$2,951,494.68` (`8,354` orders) |
| FY2025 Net Kept Revenue | `$3,597,056.43` (`10,053` orders, **+21.9% YoY**) |
| Total Net Kept Revenue (2 yrs) | **`$6,548,551.11`** (`18,687` non-cancelled orders) |
| Gross Profit / Margin | **`$3,139,288.06` (47.94%)** |
| Unique Active Buyers | **`3,921`** (**76.0%** repeat rate) |
| Average Order Value (Kept / Billed) | **`$355.76`** / `$431.56` |
| Line-Item Return Rate | **`6.10%`** (Apparel & Fashion highest at `12.23%`) |
| Marketing ROAS (240 Campaigns) | **`3.83x`** blended (`$935,989.80` spend) |
| Data Quality Verification | **0** duplicate PKs · **0** FK orphans · **`$0.0000`** max math error |

---

## Repository Structure

```text
Ecommerce-Analytics-Portfolio/
├── Ecommerce-Analytics-Portfolio/
│   ├── 01_Dataset/
│   │   ├── raw/                        # 9 raw CSVs + data_dictionary.csv + GlobalShop_Online_Raw.xlsx
│   │   └── cleaned/                    # 9 cleaned CSVs + data_dictionary.csv + data_quality_log.csv + Cleaned.xlsx
│   ├── 02_Excel/
│   │   ├── cleaning.xlsx               # Reconciliation formulas, audit log & before/after fixes
│   │   └── sales_dashboard.xlsx        # Executive KPI cards + 4 live Excel 365 charts
│   ├── 03_SQL/
│   │   ├── ecommerce_analytics_mysql93_schema.sql   # MySQL 9.3 DDL, PK/FK, CHECKs, indexes & BI views
│   │   ├── ecommerce_analytics_mysql93_queries.sql  # 13 analytical topics (CTEs, windows, RFM, YoY)
│   │   ├── ecommerce_analytics_sql_guide.md         # Clause-by-clause walkthrough + verified outputs
│   │   ├── database_schema.sql                      # Full 9-table schema
│   │   ├── data_cleaning.sql                        # Staging -> clean SQL views
│   │   └── business_queries.sql                     # 12 executive BI queries
│   ├── 04_Python/
│   │   ├── data_cleaning.ipynb
│   │   ├── exploratory_analysis.ipynb
│   │   ├── customer_segmentation.ipynb
│   │   └── sales_forecasting.ipynb
│   ├── 05_PowerBI/
│   │   ├── power_query_import.m                     # Power Query M scripts
│   │   ├── dax_measures.dax                         # DateTable + verified KPI DAX library
│   │   ├── powerbi_theme.json                       # Executive 8-color theme
│   │   └── POWERBI_EXECUTIVE_DASHBOARD_GUIDE.md     # 4-page CEO blueprint, drill-through & tooltips
│   ├── 06_AI_Assistant/
│   │   ├── app.py                                   # Streamlit 4-tab UI + CLI modes
│   │   ├── sql_agent.py                             # Safe NL -> SQL manager chatbot
│   │   ├── sql_validator.py                         # Allowlist + read-only SQL guardrails
│   │   ├── db_connector.py                          # Engine-level read-only SQLite / MySQL 9.3
│   │   ├── analytics_engine.py                      # Root-cause diagnostics, RFM & action plan
│   │   ├── reporting.py                             # Daily / Weekly / Monthly summaries + Power BI exports
│   │   ├── visualizer.py                            # Auto chart generator
│   │   ├── llm.py & prompts.py                      # OpenAI / Ollama / Offline + anti-hallucination prompts
│   │   ├── test_assistant.py                        # Automated QA test suite
│   │   └── powerbi_exports/                         # Exported CSVs, Markdown briefs & charts
│   └── 07_Documentation/
│       ├── project_report.pdf                       # 2-page executive PDF report with embedded charts
│       └── README.md
├── uci_online_retail_ii/               # Reusable Phase 1–6 pipeline & Excel-to-Python teaching notebook
├── analysis/                           # Executive EDA script, insights report & LLM integration starter
├── sql/                                # Full 9-table MySQL schema & JSON schema metadata for RAG/agents
├── generate_dataset.py                 # Reproducible dataset generator (fixed seed = 42)
├── clean_and_export_excel.py           # Auditable cleaning pipeline + Excel 365 workbook exporter
└── verify_dataset.py                   # Automated FK, temporal & $0.0000 arithmetic verifier
```

> **Note on `01_Dataset/` vs. `/data/`:** To avoid committing duplicate copies of the same Excel/CSV files, `/data/` is listed in `.gitignore`. The single canonical dataset on GitHub lives in `Ecommerce-Analytics-Portfolio/01_Dataset/`.
>
> **Note on Power BI `.pbix`:** `.pbix` is a proprietary closed binary format generated solely by Microsoft Power BI Desktop. Rather than committing a broken placeholder, `05_PowerBI/` includes the verified Power Query M script, DAX library, corporate theme JSON, and Star-Schema build guide.
>
> **Note on UCI Online Retail II:** Raw UCI files are not bundled (download from [UCI ML Repository #502](https://archive.ics.uci.edu/dataset/502/online+retail+ii) into `uci_online_retail_ii/data/raw/`). Smoke-test outputs in `uci_online_retail_ii/outputs_smoke_test_globalshop/` are explicitly labeled as local synthetic data.

---

## Quick Start

```bash
# 1. Regenerate & verify synthetic datasets locally (optional — pre-built in 01_Dataset/)
python generate_dataset.py
python clean_and_export_excel.py
python verify_dataset.py

# 2. Run the AI BI Assistant tests & manager diagnostics (offline, zero API key needed)
cd Ecommerce-Analytics-Portfolio/06_AI_Assistant
python test_assistant.py
python app.py --question "What are our best-selling products?"
python app.py --diagnose
python app.py --action-plan

# 3. Launch the Streamlit web dashboard (if streamlit is installed)
streamlit run app.py
```

---

## Relational Schema (ERD)

```mermaid
erDiagram
    COUNTRIES ||--o{ CUSTOMERS : "resides in"
    COUNTRIES ||--o{ ORDERS : "shipped to"
    COUNTRIES ||--o{ MARKETING : "targets (optional)"
    CUSTOMERS ||--o{ ORDERS : "places"
    CUSTOMERS ||--o{ PAYMENTS : "pays"
    CUSTOMERS ||--o{ RETURNS : "initiates"
    MARKETING ||--o{ ORDERS : "attributes (optional)"
    ORDERS ||--|{ ORDER_ITEMS : "contains"
    ORDERS ||--|| PAYMENTS : "settled by"
    ORDERS ||--o{ RETURNS : "has"
    ORDER_ITEMS ||--o| RETURNS : "returned via"
    PRODUCTS ||--o{ ORDER_ITEMS : "sold in"
    PRODUCTS ||--o{ RETURNS : "returned"
    PRODUCTS ||--o{ INVENTORY : "stocked in"
```

---

## Author

**Mebratu Mengstu** — [GitHub @mebratu21-arch](https://github.com/mebratu21-arch)

# GlobalShop Online — End-to-End E-Commerce Analytics Portfolio

> **SYNTHETIC DATA DISCLAIMER:** All datasets, reports, dashboards, SQL queries, and AI Assistant responses are generated from **100% synthetic data** created for portfolio and educational demonstrations. No real customer, company, or payment data is included.

---

## Repository Structure

| Folder | Contents | Purpose |
|---|---|---|
| `01_Dataset/raw/` | 9 raw CSVs + `data_dictionary.csv` + `GlobalShop_Online_Raw.xlsx` | Source dataset with realistic duplicates, nulls, casing noise & blank totals |
| `01_Dataset/cleaned/` | 9 cleaned CSVs + `data_dictionary.csv` + `data_quality_log.csv` + `GlobalShop_Online_Cleaned.xlsx` | Analytics-ready dataset (0 duplicate PKs, 0 FK orphans, `$0.0000` math error) |
| `02_Excel/` | `cleaning.xlsx`, `sales_dashboard.xlsx` | Formula-driven audit reconciliation workbook & 4-chart executive dashboard |
| `03_SQL/` | `database_schema.sql`, `data_cleaning.sql`, `business_queries.sql` | MySQL 8.0+ DDL, staging-to-clean pipeline & 12 analytical queries |
| `04_Python/` | `data_cleaning.ipynb`, `exploratory_analysis.ipynb`, `customer_segmentation.ipynb`, `sales_forecasting.ipynb` | 4 Jupyter notebooks covering cleaning, EDA, RFM segmentation & H1 2026 forecast |
| `05_PowerBI/` | `README_POWERBI.md`, `dax_measures.dax`, `powerbi_theme.json` | Native Power BI Desktop build spec (see honest note on `.pbix` below) |
| `06_AI_Assistant/` | `app.py`, `llm.py`, `sql_agent.py` | Safe read-only Text-to-SQL AI assistant (SQLite offline + optional OpenAI API) |
| `07_Documentation/` | `project_report.pdf`, `README.md`, `charts/` | Executive PDF report with embedded charts & full portfolio guide |

> **Power BI `.pbix` Note:** `.pbix` is a proprietary closed binary format generated exclusively by Microsoft Power BI Desktop. To avoid providing a broken placeholder file, `05_PowerBI/` supplies the exact theme JSON, DAX measures, and Star-Schema build guide to save `ecommerce_dashboard.pbix` natively in Power BI Desktop.

---

## Key Business Highlights (FY2024–FY2025)
- **Net Merchandise Revenue:** `$3,148,571.68` (FY2024) → `$3,854,989.48` (FY2025, **+22.4% YoY**)
- **Gross Profit / Margin:** `$3,364,264.52` (**48.0%**)
- **Orders / Order Items:** `20,000` orders (`18,687` non-cancelled) • `50,684` line items • `2,888` returns
- **Net Cash Collected:** `$7,542,775.24` (after `$966,346.61` total refunds)
- **Marketing Performance:** `$935,989.80` spend → `$3,584,921.17` attributed revenue (**3.83x blended ROAS**)
- **Inventory Valuation (`2025-12-31`):** `$4,194,147.23` across 3 fulfillment centers (`WH-NA`, `WH-EU`, `WH-APAC`)

## Quick Test: AI Assistant (Offline or OpenAI)
```bash
cd 06_AI_Assistant
python app.py --question "Show revenue and margin by category"
# Optional web UI (if streamlit is installed):
streamlit run app.py
# Optional live LLM mode:
set OPENAI_API_KEY=your_key_here
```

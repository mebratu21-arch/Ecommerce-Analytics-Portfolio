# GlobalShop Online — AI-Powered E-Commerce BI Assistant

> **SYNTHETIC DATA NOTICE:** Powered by the 100% synthetic GlobalShop Online dataset (`01_Dataset/cleaned/`, FY2024–FY2025, USD). No real customer or company data is included.

---

## 1. System Architecture

```mermaid
flowchart TD
    User["Business Manager<br/>(Streamlit UI / CLI)"] --> App["app.py"]
    App --> Agent["sql_agent.py<br/>(NL -> SQL + Manager Chatbot)"]
    App --> Engine["analytics_engine.py<br/>(RFM, Root-Cause, Action Plan)"]
    App --> Report["reporting.py<br/>(Daily / Weekly / Monthly)"]
    Agent --> LLM["llm.py<br/>(OpenAI / Ollama / Offline)"]
    Agent --> Guard["sql_validator.py<br/>(Allowlist + No DDL/DML + LIMIT)"]
    Guard --> DB["db_connector.py<br/>(Read-Only SQLite / MySQL 9.3)"]
    Engine --> DB
    Report --> DB
    Agent --> Viz["visualizer.py<br/>(Auto PNG Charts)"]
    Report --> PBI["powerbi_exports/<br/>(CSVs for Power BI Refresh)"]
```

## 2. Folder Structure & Build Stages

| Stage | Module | Responsibility |
|---|---|---|
| Stage 1 — Foundation | `config.py`, `db_connector.py` | Environment config; **engine-level read-only** SQLite (`PRAGMA query_only=ON`) & MySQL 9.3 connector |
| Stage 2 — Security | `sql_validator.py` | Allowlist table check, blocks DDL/DML/comments/multi-statement injection, enforces `LIMIT` |
| Stage 3 — LLM Layer | `prompts.py`, `llm.py`, `sql_agent.py` | Versioned anti-hallucination prompts; OpenAI / local Ollama / offline deterministic fallback |
| Stage 4 — Intelligence | `analytics_engine.py` | RFM churn alerts, Volume vs. AOV revenue decline decomposition, prioritized action plan |
| Stage 5 — Reporting & Viz | `reporting.py`, `visualizer.py` | Automated Daily/Weekly/Monthly summaries, Power BI CSV exports, auto-generated PNG charts |
| Stage 6 — Interface & QA | `app.py`, `test_assistant.py` | 4-tab Streamlit dashboard + CLI modes + automated verification suite |

---

## 3. MySQL 9.3 Read-Only Database Setup (Production)
NEVER connect an AI assistant using `root`! Create a dedicated read-only user:
```sql
CREATE USER 'bi_readonly'@'%' IDENTIFIED BY 'REPLACE_WITH_STRONG_PASSWORD';
GRANT SELECT ON ecommerce_analytics.* TO 'bi_readonly'@'%';
FLUSH PRIVILEGES;
```
Then set environment variables:
```bash
set BI_DB_BACKEND=mysql
set MYSQL_HOST=127.0.0.1
set MYSQL_READONLY_USER=bi_readonly
set MYSQL_READONLY_PASSWORD=REPLACE_WITH_STRONG_PASSWORD
set MYSQL_DATABASE=ecommerce_analytics
```

## 4. LLM Provider Options
- **Offline (default if no API key):** Deterministic router & evidence formatter — zero cost, 100% reproducible.
- **OpenAI API:** Set `OPENAI_API_KEY=...` and `BI_LLM_PROVIDER=openai`.
- **Locally Hosted (Ollama):** Run `ollama pull llama3.1:8b`, then set `BI_LLM_PROVIDER=ollama`.

## 5. Running & Testing
```bash
# Install dependencies (optional if using Streamlit / OpenAI)
pip install -r requirements.txt

# Run automated verification tests
python test_assistant.py

# Ask manager questions via CLI
python app.py --question "What are our best-selling products?"
python app.py --question "Which country generates the most revenue?"
python app.py --question "Which customers are likely to stop purchasing?"
python app.py --diagnose
python app.py --action-plan

# Automated reports & Power BI exports
python app.py --report monthly
python app.py --export-powerbi

# Launch Streamlit executive web UI
streamlit run app.py
```

## 6. Deployment Recommendations
- **Local / Team Demo:** Containerize with a minimal `python:3.12-slim` image running `streamlit run app.py --server.port=8501 --server.address=0.0.0.0`, mounting secrets via environment variables (never hardcoded!).
- **Power BI Integration:** Schedule `python app.py --export-powerbi` (Windows Task Scheduler / cron) to refresh `powerbi_exports/*.csv`, and point Power BI Desktop/Service to that folder for automated KPI & RFM dashboard refreshes.

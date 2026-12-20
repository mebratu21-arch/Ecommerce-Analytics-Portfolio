"""
GlobalShop Online — AI BI Assistant Configuration
File: 06_AI_Assistant/config.py
DISCLAIMER: Uses 100% synthetic data from ../01_Dataset/cleaned/.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PORTFOLIO_ROOT = BASE_DIR.parent
DATA_DIR = PORTFOLIO_ROOT / "01_Dataset" / "cleaned"
EXPORT_DIR = BASE_DIR / "powerbi_exports"
CHART_DIR = EXPORT_DIR / "charts"

TABLES = [
    "countries", "customers", "products", "inventory",
    "marketing", "orders", "order_items", "payments", "returns",
]


@dataclass(frozen=True)
class Settings:
    # Database backend: "sqlite" (default, zero-setup) or "mysql"
    db_backend: str = os.getenv("BI_DB_BACKEND", "sqlite").lower()
    mysql_host: str = os.getenv("MYSQL_HOST", "127.0.0.1")
    mysql_port: int = int(os.getenv("MYSQL_PORT", "3306"))
    mysql_user: str = os.getenv("MYSQL_READONLY_USER", "bi_readonly")
    mysql_password: str = os.getenv("MYSQL_READONLY_PASSWORD", "")
    mysql_database: str = os.getenv("MYSQL_DATABASE", "ecommerce_analytics")

    # LLM backend: "auto" (OpenAI -> Ollama -> Offline), "openai", "ollama", or "offline"
    llm_provider: str = os.getenv("BI_LLM_PROVIDER", "auto").lower()
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434/v1")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

    # Safety limits
    max_sql_rows: int = int(os.getenv("BI_MAX_SQL_ROWS", "500"))
    sql_timeout_sec: float = float(os.getenv("BI_SQL_TIMEOUT_SEC", "10"))


SETTINGS = Settings()

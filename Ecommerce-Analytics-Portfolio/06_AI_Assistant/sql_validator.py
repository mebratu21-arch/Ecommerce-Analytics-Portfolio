"""
GlobalShop Online — Strict Read-Only SQL Validator
File: 06_AI_Assistant/sql_validator.py

Prevents destructive SQL, multi-statement injection, comment obfuscation,
access to system/metadata tables, and unbounded result sets.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Allowed tables (allowlist approach > blacklist!)
ALLOWED_TABLES = {
    "countries", "customers", "products", "inventory",
    "marketing", "orders", "order_items", "payments", "returns",
    "vw_active_sales_orders", "vw_net_sales_order_items",
}

FORBIDDEN_KEYWORDS = re.compile(
    r"\b("
    r"INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|REPLACE|MERGE|GRANT|REVOKE|"
    r"ATTACH|DETACH|PRAGMA|EXEC|EXECUTE|CALL|SET|LOCK|UNLOCK|LOAD_FILE|OUTFILE|DUMPFILE|"
    r"INTO\s+OUTFILE|INTO\s+DUMPFILE|SLEEP|BENCHMARK|INFORMATION_SCHEMA|SQLITE_MASTER|"
    r"MYSQL|PERFORMANCE_SCHEMA|SYS"
    r")\b",
    re.IGNORECASE,
)

# Strip SQL string literals before scanning for comments/keywords to reduce false positives
STR_LITERAL_RE = re.compile(r"'(?:''|[^'])*'")
BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
LINE_COMMENT_RE = re.compile(r"--[^\n]*")


@dataclass(frozen=True)
class ValidationResult:
    is_valid: bool
    sanitized_sql: str
    reason: str = ""


def strip_markdown_fences(text: str) -> str:
    t = text.strip()
    m = re.search(r"```(?:sql)?\s*(.*?)```", t, re.DOTALL | re.IGNORECASE)
    return m.group(1).strip() if m else t


def validate_and_sanitize_sql(raw_sql: str, max_rows: int = 500) -> ValidationResult:
    sql = strip_markdown_fences(raw_sql).strip()
    if not sql:
        return ValidationResult(False, "", "Empty SQL query.")

    # Remove trailing single semicolon only
    if sql.endswith(";"):
        sql = sql[:-1].strip()

    # Reject any remaining semicolon (multi-statement injection!)
    sql_no_strings = STR_LITERAL_RE.sub("''", sql)
    if ";" in sql_no_strings:
        return ValidationResult(False, "", "Blocked: multiple SQL statements are not allowed.")

    # Reject comments (commonly used to hide injected payloads)
    if BLOCK_COMMENT_RE.search(sql_no_strings) or LINE_COMMENT_RE.search(sql_no_strings):
        return ValidationResult(False, "", "Blocked: SQL comments are not allowed in generated queries.")

    # Must start with SELECT or WITH
    if not re.match(r"^(SELECT|WITH)\b", sql_no_strings, re.IGNORECASE):
        return ValidationResult(False, "", "Blocked: only read-only SELECT / WITH queries are allowed.")

    # Check forbidden DDL/DML/system keywords
    bad = FORBIDDEN_KEYWORDS.search(sql_no_strings)
    if bad:
        return ValidationResult(False, "", f"Blocked forbidden keyword: '{bad.group(1)}'.")

    # Ensure every FROM / JOIN target is in the allowlist (skip CTE aliases!)
    cte_names = {
        m.group(1).lower()
        for m in re.finditer(r"(?:\bWITH|,)\s*([a-zA-Z_][a-zA-Z0-9_]*)\s+AS\s*\(", sql_no_strings, re.IGNORECASE)
    }
    referenced = [
        m.group(1).lower()
        for m in re.finditer(r"\b(?:FROM|JOIN)\s+([a-zA-Z_][a-zA-Z0-9_]*)\b", sql_no_strings, re.IGNORECASE)
    ]
    for tbl in referenced:
        if tbl not in ALLOWED_TABLES and tbl not in cte_names:
            return ValidationResult(False, "", f"Blocked unauthorized table reference: '{tbl}'.")

    # Enforce LIMIT cap if not present
    if not re.search(r"\bLIMIT\s+\d+\b", sql_no_strings, re.IGNORECASE):
        sql = f"{sql}\nLIMIT {int(max_rows)}"

    return ValidationResult(True, sql, "OK")

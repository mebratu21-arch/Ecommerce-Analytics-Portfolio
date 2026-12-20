"""
GlobalShop Online — Read-Only Database Connector (SQLite & MySQL)
File: 06_AI_Assistant/db_connector.py

Enforces read-only access at the ENGINE level (not just SQL regex!):
  - SQLite: PRAGMA query_only = ON after loading CSVs into memory.
  - MySQL: connects strictly using MYSQL_READONLY_USER (GRANT SELECT ONLY).
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Dict, List

import pandas as pd

from config import DATA_DIR, SETTINGS, TABLES


class ReadOnlyDatabase:
    def __init__(self, backend: str | None = None, data_dir: Path = DATA_DIR) -> None:
        self.backend = (backend or SETTINGS.db_backend).lower()
        self.data_dir = data_dir
        self._sqlite_conn: sqlite3.Connection | None = None
        self._mysql_conn = None
        self.schema_summary: str = ""
        self.row_counts: Dict[str, int] = {}

        if self.backend == "mysql":
            self._init_mysql()
        else:
            self.backend = "sqlite"
            self._init_sqlite()

    def _init_sqlite(self) -> None:
        conn = sqlite3.connect(":memory:", check_same_thread=False)
        lines: List[str] = []
        for tbl in TABLES:
            csv_path = self.data_dir / f"{tbl}.csv"
            if not csv_path.exists():
                continue
            df = pd.read_csv(csv_path)
            df.to_sql(tbl, conn, index=False, if_exists="replace")
            self.row_counts[tbl] = len(df)
            cols = ", ".join(f"{c} ({str(df[c].dtype)})" for c in df.columns)
            lines.append(f"- {tbl} [{len(df):,} rows]: {cols}")

        # Engine-level read-only lock: even if validator were bypassed, writes fail!
        conn.execute("PRAGMA query_only = ON;")
        self._sqlite_conn = conn
        self.schema_summary = "\n".join(lines)

    def _init_mysql(self) -> None:
        import mysql.connector

        self._mysql_conn = mysql.connector.connect(
            host=SETTINGS.mysql_host,
            port=SETTINGS.mysql_port,
            user=SETTINGS.mysql_user,
            password=SETTINGS.mysql_password,
            database=SETTINGS.mysql_database,
            autocommit=True,
        )
        cur = self._mysql_conn.cursor()
        # Session-level read-only enforcement
        cur.execute("SET SESSION TRANSACTION READ ONLY;")
        cur.execute("SHOW TABLES;")
        tables = [row[0] for row in cur.fetchall()]
        lines: List[str] = []
        for tbl in tables:
            cur.execute(f"DESCRIBE `{tbl}`;")
            cols = ", ".join(f"{r[0]} ({r[1]})" for r in cur.fetchall())
            lines.append(f"- {tbl}: {cols}")
        cur.close()
        self.schema_summary = "\n".join(lines)

    @property
    def dialect(self) -> str:
        return "MySQL 9.3" if self.backend == "mysql" else "SQLite 3"

    def execute_readonly(self, sql: str) -> pd.DataFrame:
        if self.backend == "mysql":
            assert self._mysql_conn is not None
            return pd.read_sql(sql, self._mysql_conn)
        assert self._sqlite_conn is not None
        return pd.read_sql_query(sql, self._sqlite_conn)

    def close(self) -> None:
        if self._sqlite_conn is not None:
            self._sqlite_conn.close()
        if self._mysql_conn is not None:
            self._mysql_conn.close()

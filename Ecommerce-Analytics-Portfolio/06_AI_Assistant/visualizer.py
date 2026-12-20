"""
GlobalShop Online — Automated Chart Generator for Validated Query Results
File: 06_AI_Assistant/visualizer.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import CHART_DIR

plt.rcParams["text.parse_math"] = False
NAVY = "#1B365D"
BLUE = "#2E6B9E"
TEAL = "#0F766E"


def auto_plot_dataframe(
    df: pd.DataFrame,
    title: str,
    output_path: Optional[Path] = None,
) -> Optional[Path]:
    """Automatically creates a clean bar or line chart from a validated query result."""
    if df.empty or len(df.columns) < 2:
        return None

    # Pick first non-numeric column as x-axis/category, and first meaningful numeric column as metric
    num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    cat_cols = [c for c in df.columns if c not in num_cols]
    if not num_cols or not cat_cols:
        return None

    x_col = cat_cols[0]
    # Prefer revenue/profit/roas/count metric automatically
    preferred = [c for c in num_cols if any(k in c.lower() for k in ("rev", "profit", "roas", "spend", "refund", "count", "orders"))]
    y_col = preferred[0] if preferred else num_cols[0]

    plot_df = df[[x_col, y_col]].head(12).copy()
    is_time = any(k in x_col.lower() for k in ("month", "date", "period", "year", "week"))

    fig, ax = plt.subplots(figsize=(8.8, 4.0), dpi=150)
    if is_time:
        plot_df = plot_df.sort_values(x_col)
        ax.plot(plot_df[x_col].astype(str), plot_df[y_col], marker="o", linewidth=2.2, color=NAVY)
        ax.tick_params(axis="x", rotation=40, labelsize=8)
    else:
        plot_df = plot_df.sort_values(y_col, ascending=True)
        labels = plot_df[x_col].astype(str).apply(lambda s: s if len(s) <= 30 else s[:29] + "…")
        bars = ax.barh(labels, plot_df[y_col], color=TEAL if "roas" in y_col.lower() else BLUE)
        ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=7.5, color=NAVY)

    ax.set_title(title[:70], fontsize=11, fontweight="bold", color=NAVY)
    ax.set_ylabel(y_col if is_time else "")
    ax.set_xlabel("" if is_time else y_col)
    ax.grid(axis="y" if is_time else "x", linestyle="--", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()

    if output_path is None:
        CHART_DIR.mkdir(parents=True, exist_ok=True)
        safe = "".join(ch if ch.isalnum() else "_" for ch in title.lower())[:40].strip("_")
        output_path = CHART_DIR / f"{safe or 'chart'}.png"
    else:
        output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path

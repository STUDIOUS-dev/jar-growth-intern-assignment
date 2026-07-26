from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

# Allow standalone and imported execution
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.utils import merge_orders_details, print_stage, fmt_currency, fmt_pct


# ── Output dirs ────────────────────────────────────────────────────────────

TABLES_DIR = _PROJECT_ROOT / "outputs" / "tables"
CHARTS_DIR = _PROJECT_ROOT / "outputs" / "charts"


# ── Chart styling ──────────────────────────────────────────────────────────

# Jar brand-inspired palette
COLORS = ["#6C3CE1", "#FF6B6B", "#4ECDC4", "#F7DC6F", "#BB8FCE"]

def _style_ax(ax: plt.Axes, title: str, xlabel: str, ylabel: str) -> None:
    """Apply consistent chart styling."""
    ax.set_title(title, fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="both", labelsize=10)


# ── Analysis functions ─────────────────────────────────────────────────────

def category_summary(merged: pd.DataFrame) -> pd.DataFrame:
    """Compute per-category sales, profit, margin, and order count."""
    agg = (
        merged.groupby("Category")
        .agg(
            Total_Sales=("Amount", "sum"),
            Total_Profit=("Profit", "sum"),
            Avg_Profit_Per_Order=("Profit", "mean"),
            Order_Count=("Order ID", "nunique"),
            Line_Items=("Order ID", "count"),
        )
        .reset_index()
    )
    agg["Profit_Margin_Pct"] = (agg["Total_Profit"] / agg["Total_Sales"] * 100).round(2)
    agg = agg.sort_values("Total_Sales", ascending=False).reset_index(drop=True)
    return agg


def subcategory_summary(merged: pd.DataFrame) -> pd.DataFrame:
    """Compute per-sub-category metrics within each category."""
    agg = (
        merged.groupby(["Category", "Sub-Category"])
        .agg(
            Total_Sales=("Amount", "sum"),
            Total_Profit=("Profit", "sum"),
            Avg_Profit_Per_Order=("Profit", "mean"),
            Order_Count=("Order ID", "nunique"),
        )
        .reset_index()
    )
    agg["Profit_Margin_Pct"] = (agg["Total_Profit"] / agg["Total_Sales"] * 100).round(2)
    agg = agg.sort_values(
        ["Category", "Total_Sales"], ascending=[True, False]
    ).reset_index(drop=True)
    return agg


# ── Chart functions ────────────────────────────────────────────────────────

def chart_sales_by_category(cat_df: pd.DataFrame, out_dir: Path) -> Path:
    """Bar chart of Total Sales by Category."""
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(
        cat_df["Category"],
        cat_df["Total_Sales"],
        color=COLORS[: len(cat_df)],
        edgecolor="white",
        linewidth=0.8,
    )
    # Value labels
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + height * 0.02,
            fmt_currency(height),
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )
    _style_ax(ax, "Total Sales by Category", "Category", "Total Sales (₹)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    fig.tight_layout()
    path = out_dir / "sales_by_category.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_margin_by_category(cat_df: pd.DataFrame, out_dir: Path) -> Path:
    """Bar chart of Profit Margin % by Category."""
    fig, ax = plt.subplots(figsize=(8, 5))
    colors_margin = [
        "#4ECDC4" if m >= 0 else "#FF6B6B" for m in cat_df["Profit_Margin_Pct"]
    ]
    bars = ax.bar(
        cat_df["Category"],
        cat_df["Profit_Margin_Pct"],
        color=colors_margin,
        edgecolor="white",
        linewidth=0.8,
    )
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + (0.3 if height >= 0 else -1.5),
            fmt_pct(height),
            ha="center",
            va="bottom" if height >= 0 else "top",
            fontsize=10,
            fontweight="bold",
        )
    _style_ax(ax, "Profit Margin % by Category", "Category", "Profit Margin (%)")
    ax.axhline(0, color="grey", linewidth=0.5, linestyle="--")
    fig.tight_layout()
    path = out_dir / "profit_margin_by_category.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


# ── Pipeline entry point ──────────────────────────────────────────────────

def run(
    orders: pd.DataFrame,
    details: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """Execute Q1 Part 1 analysis.

    Returns
    -------
    merged : pd.DataFrame
    cat_df : pd.DataFrame   (category summary)
    subcat_df : pd.DataFrame (sub-category summary)
    merge_report : dict
    """
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    # Merge
    merged, merge_report = merge_orders_details(orders, details)
    print_stage(
        "Q1 Part 1 — Merge",
        rows_after_merge=merge_report["rows_after_merge"],
        match_rate=fmt_pct(merge_report["match_rate_pct"]),
        orphan_orders=merge_report["orphan_in_orders"],
        orphan_details=merge_report["orphan_in_details"],
    )

    # Category summary
    cat_df = category_summary(merged)
    cat_df.to_csv(TABLES_DIR / "category_summary.csv", index=False)

    # Sub-category summary
    subcat_df = subcategory_summary(merged)
    subcat_df.to_csv(TABLES_DIR / "subcategory_summary.csv", index=False)

    print_stage(
        "Q1 Part 1 — Category Summary",
        **{
            row["Category"]: f"Sales={fmt_currency(row['Total_Sales'])}, "
            f"Margin={fmt_pct(row['Profit_Margin_Pct'])}"
            for _, row in cat_df.iterrows()
        },
    )

    # Charts
    chart_sales_by_category(cat_df, CHARTS_DIR)
    chart_margin_by_category(cat_df, CHARTS_DIR)
    print("  Charts saved to outputs/charts/")

    return merged, cat_df, subcat_df, merge_report


# ── Standalone execution ──────────────────────────────────────────────────

if __name__ == "__main__":
    from src.load_data import load_all

    orders, details, _, _ = load_all()
    run(orders, details)
    print("\n✓ Q1 Part 1 complete.")

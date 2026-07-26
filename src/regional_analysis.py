from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.utils import print_stage, fmt_currency, fmt_pct

TABLES_DIR = _PROJECT_ROOT / "outputs" / "tables"
CHARTS_DIR = _PROJECT_ROOT / "outputs" / "charts"

COLORS = ["#6C3CE1", "#FF6B6B", "#4ECDC4", "#F7DC6F", "#BB8FCE"]


def _top_states_by_orders(orders: pd.DataFrame, n: int = 5) -> list[str]:
    """Return the top *n* states by unique Order ID count."""
    counts = (
        orders.groupby("State")["Order ID"]
        .nunique()
        .sort_values(ascending=False)
    )
    return counts.head(n).index.tolist()


def _state_summary(merged: pd.DataFrame, top_states: list[str]) -> pd.DataFrame:
    """Compute state-level metrics for the given states."""
    subset = merged[merged["State"].isin(top_states)]
    agg = (
        subset.groupby("State")
        .agg(
            Total_Sales=("Amount", "sum"),
            Total_Profit=("Profit", "sum"),
            Avg_Profit=("Profit", "mean"),
            Order_Count=("Order ID", "nunique"),
        )
        .reset_index()
    )
    agg["Profit_Margin_Pct"] = (agg["Total_Profit"] / agg["Total_Sales"] * 100).round(2)
    agg = agg.sort_values("Order_Count", ascending=False).reset_index(drop=True)
    return agg


def _city_breakdown(merged: pd.DataFrame, top_states: list[str]) -> pd.DataFrame:
    """Compute city-level breakdown within the top states."""
    subset = merged[merged["State"].isin(top_states)]
    agg = (
        subset.groupby(["State", "City"])
        .agg(
            Total_Sales=("Amount", "sum"),
            Total_Profit=("Profit", "sum"),
            Avg_Profit=("Profit", "mean"),
            Order_Count=("Order ID", "nunique"),
        )
        .reset_index()
    )
    agg["Profit_Margin_Pct"] = (agg["Total_Profit"] / agg["Total_Sales"] * 100).round(2)
    agg = agg.sort_values(
        ["State", "Order_Count"], ascending=[True, False]
    ).reset_index(drop=True)
    return agg


# ── Charts ─────────────────────────────────────────────────────────────────

def _chart_sales_by_state(state_df: pd.DataFrame, out_dir: Path) -> None:
    """Bar chart of Total Sales by State (top 5)."""
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(
        state_df["State"],
        state_df["Total_Sales"],
        color=COLORS[: len(state_df)],
        edgecolor="white",
        linewidth=0.8,
    )
    for bar in bars:
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + h * 0.02,
            fmt_currency(h),
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_title("Total Sales — Top 5 States by Order Volume", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("State", fontsize=11)
    ax.set_ylabel("Total Sales (₹)", fontsize=11)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(out_dir / "sales_by_state_top5.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def _chart_avg_profit_by_state(state_df: pd.DataFrame, out_dir: Path) -> None:
    """Bar chart of Avg Profit by State (top 5)."""
    fig, ax = plt.subplots(figsize=(9, 5))
    colors_margin = [
        "#4ECDC4" if p >= 0 else "#FF6B6B" for p in state_df["Avg_Profit"]
    ]
    bars = ax.bar(
        state_df["State"],
        state_df["Avg_Profit"],
        color=colors_margin,
        edgecolor="white",
        linewidth=0.8,
    )
    for bar in bars:
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + (1 if h >= 0 else -3),
            fmt_currency(h),
            ha="center",
            va="bottom" if h >= 0 else "top",
            fontsize=9,
            fontweight="bold",
        )
    ax.set_title("Avg Profit per Line Item — Top 5 States", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("State", fontsize=11)
    ax.set_ylabel("Avg Profit (₹)", fontsize=11)
    ax.axhline(0, color="grey", linewidth=0.5, linestyle="--")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    
    # Pad bottom y-limit so negative labels don't collide with x-axis tick labels
    min_val = state_df["Avg_Profit"].min()
    if min_val < 0:
        ax.set_ylim(bottom=min_val * 1.5)

    fig.tight_layout()
    fig.savefig(out_dir / "avg_profit_by_state_top5.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


# ── Pipeline entry point ──────────────────────────────────────────────────

def run(
    orders: pd.DataFrame,
    merged: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Execute Q1 Part 3 analysis.

    Returns
    -------
    state_df : pd.DataFrame
    city_df  : pd.DataFrame
    """
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    top_states = _top_states_by_orders(orders, n=5)

    state_df = _state_summary(merged, top_states)
    state_df.to_csv(TABLES_DIR / "regional_summary.csv", index=False)

    city_df = _city_breakdown(merged, top_states)
    city_df.to_csv(TABLES_DIR / "city_breakdown.csv", index=False)

    print_stage(
        "Q1 Part 3 — Regional Performance (Top 5 States)",
        top_states=", ".join(top_states),
        **{
            row["State"]: f"Orders={row['Order_Count']}, "
            f"Sales={fmt_currency(row['Total_Sales'])}, "
            f"Margin={fmt_pct(row['Profit_Margin_Pct'])}"
            for _, row in state_df.iterrows()
        },
    )

    _chart_sales_by_state(state_df, CHARTS_DIR)
    _chart_avg_profit_by_state(state_df, CHARTS_DIR)
    print("  Charts saved to outputs/charts/")

    return state_df, city_df


# ── Standalone execution ──────────────────────────────────────────────────

if __name__ == "__main__":
    from src.load_data import load_all
    from src.utils import merge_orders_details

    orders, details, _, _ = load_all()
    merged, _ = merge_orders_details(orders, details)
    run(orders, merged)
    print("\n✓ Q1 Part 3 complete.")

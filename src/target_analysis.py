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

from src.utils import pct_change_series, achievement_pct, print_stage, fmt_currency, fmt_pct

TABLES_DIR = _PROJECT_ROOT / "outputs" / "tables"
CHARTS_DIR = _PROJECT_ROOT / "outputs" / "charts"

# Target dataset uses month numbers that map to a fiscal year (Apr=4 → Mar=3).
# Orders span Jan 2018 – Dec 2019.  We aggregate actual sales by calendar
# month *across all years* so each month (1-12) has a single aggregated
# actual figure comparable to the single target per month.

FLUCTUATION_THRESHOLD = 20.0  # ±20% MoM target change = significant


def _build_furniture_target(targets: pd.DataFrame) -> pd.DataFrame:
    """Filter targets to Furniture and compute MoM % change."""
    furn = targets[targets["Category"] == "Furniture"].copy()

    # Sort by month number — the target table is ordered Apr(4)…Mar(3)
    # which is fiscal-year order.  We keep that order.
    furn = furn.sort_values("Month of Order Date").reset_index(drop=True)

    furn["MoM_Target_Change_Pct"] = pct_change_series(furn["Target"])
    furn["Significant_Fluctuation"] = (
        furn["MoM_Target_Change_Pct"].abs() > FLUCTUATION_THRESHOLD
    )
    return furn


def _build_furniture_actual(merged: pd.DataFrame) -> pd.DataFrame:
    """Aggregate actual Furniture Amount by calendar month across all years."""
    furn = merged[merged["Category"] == "Furniture"].copy()
    furn["Month_Num"] = pd.to_datetime(furn["Order Date"]).dt.month

    actual = (
        furn.groupby("Month_Num")
        .agg(Actual_Sales=("Amount", "sum"))
        .reset_index()
    )
    return actual


def run(
    merged: pd.DataFrame,
    targets: pd.DataFrame,
) -> pd.DataFrame:
    """Execute Q1 Part 2 analysis.

    Returns the furniture_target_vs_actual DataFrame.
    """
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    furn_target = _build_furniture_target(targets)
    furn_actual = _build_furniture_actual(merged)

    # Join on Month_Num
    result = furn_target.merge(furn_actual, on="Month_Num", how="left")
    result["Actual_Sales"] = result["Actual_Sales"].fillna(0)
    result["Achievement_Pct"] = result.apply(
        lambda r: achievement_pct(r["Actual_Sales"], r["Target"]), axis=1
    )

    # Build a nice month label for display
    month_names = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
        7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
    }
    result["Month_Label"] = result["Month_Num"].map(month_names)

    # Save
    out_cols = [
        "Month_Label", "Month_Num", "Target", "Actual_Sales",
        "Achievement_Pct", "MoM_Target_Change_Pct", "Significant_Fluctuation",
    ]
    result[out_cols].to_csv(TABLES_DIR / "furniture_target_vs_actual.csv", index=False)

    print_stage(
        "Q1 Part 2 — Furniture Target vs Actual",
        months_with_data=int((result["Actual_Sales"] > 0).sum()),
        avg_achievement=fmt_pct(result["Achievement_Pct"].mean()),
        significant_fluctuation_months=int(result["Significant_Fluctuation"].sum()),
    )

    # ── Chart ──────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(10, 5.5))

    ax.plot(
        result["Month_Label"],
        result["Target"],
        marker="o",
        linewidth=2.2,
        color="#6C3CE1",
        label="Target",
        zorder=3,
    )
    ax.plot(
        result["Month_Label"],
        result["Actual_Sales"],
        marker="s",
        linewidth=2.2,
        color="#FF6B6B",
        label="Actual Sales",
        zorder=3,
    )

    # Annotate flagged months
    flagged = result[result["Significant_Fluctuation"]]
    for _, row in flagged.iterrows():
        ax.annotate(
            f"MoM {row['MoM_Target_Change_Pct']:+.1f}%",
            xy=(row["Month_Label"], row["Target"]),
            xytext=(0, 14),
            textcoords="offset points",
            fontsize=8,
            fontweight="bold",
            color="#6C3CE1",
            ha="center",
            arrowprops=dict(arrowstyle="->", color="#6C3CE1", lw=0.8),
        )

    ax.set_title(
        "Furniture: Target vs Actual Sales by Month",
        fontsize=14,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Month", fontsize=11)
    ax.set_ylabel("Sales (₹)", fontsize=11)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
    ax.legend(fontsize=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "furniture_target_vs_actual.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  Chart saved to outputs/charts/furniture_target_vs_actual.png")

    return result


# ── Standalone execution ──────────────────────────────────────────────────

if __name__ == "__main__":
    from src.load_data import load_all
    from src.utils import merge_orders_details

    orders, details, targets, _ = load_all()
    merged, _ = merge_orders_details(orders, details)
    run(merged, targets)
    print("\n✓ Q1 Part 2 complete.")

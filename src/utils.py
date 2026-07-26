from __future__ import annotations

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# Merge helpers
# ---------------------------------------------------------------------------

def merge_orders_details(
    orders: pd.DataFrame,
    details: pd.DataFrame,
    key: str = "Order ID",
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Merge List of Orders with Order Details on *key*.

    Returns
    -------
    merged : pd.DataFrame
        Inner-joined DataFrame.
    report : dict
        Merge diagnostics — counts of orphaned IDs on each side,
        rows before/after, and match-rate percentage.
    """
    ids_orders = set(orders[key].unique())
    ids_details = set(details[key].unique())

    orphan_orders = ids_orders - ids_details
    orphan_details = ids_details - ids_orders

    merged = orders.merge(details, on=key, how="inner")

    report = {
        "orders_unique_ids": len(ids_orders),
        "details_unique_ids": len(ids_details),
        "orphan_in_orders": len(orphan_orders),
        "orphan_in_details": len(orphan_details),
        "rows_after_merge": len(merged),
        "match_rate_pct": round(
            len(ids_orders & ids_details) / max(len(ids_orders), 1) * 100, 2
        ),
    }
    return merged, report


# ---------------------------------------------------------------------------
# Month bucketing
# ---------------------------------------------------------------------------

def add_order_month(df: pd.DataFrame, date_col: str = "Order Date") -> pd.DataFrame:
    """Add a *Order_Month* column (period[M]) derived from *date_col*."""
    df = df.copy()
    df["Order_Month"] = pd.to_datetime(df[date_col]).dt.to_period("M")
    return df


def target_month_key(dt: pd.Timestamp) -> int:
    """Extract the calendar-month integer (1-12) from a target date."""
    return dt.month


# ---------------------------------------------------------------------------
# Percent-change & achievement
# ---------------------------------------------------------------------------

def pct_change_series(s: pd.Series) -> pd.Series:
    """Month-over-month percent change; first value is NaN."""
    return s.pct_change() * 100


def achievement_pct(actual: float, target: float) -> float:
    """Actual / Target * 100, safe against zero target."""
    if target == 0:
        return np.nan
    return round(actual / target * 100, 2)


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------

def fmt_currency(value: float, prefix: str = "₹") -> str:
    """Format *value* as Indian-style currency string."""
    if pd.isna(value):
        return "—"
    return f"{prefix}{value:,.0f}"


def fmt_pct(value: float, decimals: int = 1) -> str:
    """Format *value* as a percentage string."""
    if pd.isna(value):
        return "-"
    return f"{value:.{decimals}f}%"


def print_stage(title: str, **kwargs: object) -> None:
    """Print a clearly delimited console summary for a pipeline stage."""
    print(f"\n{'-'*60}")
    print(f"  {title}")
    print(f"{'-'*60}")
    for k, v in kwargs.items():
        label = k.replace("_", " ").title()
        print(f"  {label}: {v}")
    print()

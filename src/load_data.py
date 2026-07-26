from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
import numpy as np

# ── Configuration ──────────────────────────────────────────────────────────
CONFIG = {
    "data_dir": os.path.join(os.path.dirname(os.path.dirname(__file__)), "data"),
    "orders_file": "List_of_Orders",
    "details_file": "Order_Details",
    "target_file": "Sales_target",
    "supported_ext": [".xlsx", ".csv"],
}


# ── File discovery ─────────────────────────────────────────────────────────

def _find_file(base_name: str, data_dir: str | None = None) -> Path:
    """Locate *base_name*.csv or *base_name*.xlsx in *data_dir*."""
    data_dir = data_dir or CONFIG["data_dir"]
    for ext in CONFIG["supported_ext"]:
        candidate = Path(data_dir) / f"{base_name}{ext}"
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        f"Cannot find {base_name} with extensions "
        f"{CONFIG['supported_ext']} in {data_dir}"
    )


def _read_auto(path: Path) -> pd.DataFrame:
    """Read a .csv or .xlsx (first sheet) into a DataFrame."""
    if path.suffix == ".csv":
        return pd.read_csv(path)
    elif path.suffix == ".xlsx":
        return pd.read_excel(path)
    else:
        raise ValueError(f"Unsupported file format: {path.suffix}")


# ── Cleaning functions ─────────────────────────────────────────────────────

def _clean_orders(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Clean the List of Orders DataFrame.

    Returns the cleaned DataFrame and a list of log messages.
    """
    log: list[str] = []
    original_len = len(df)

    # Strip whitespace from string columns (exclude Order Date which may contain datetime objects)
    for col in df.select_dtypes(include="object").columns:
        if col != "Order Date":
            df[col] = df[col].astype(str).str.strip()

    # Parse Order Date
    df["Order Date"] = pd.to_datetime(
        df["Order Date"], format="mixed", dayfirst=True, errors="coerce"
    )
    null_dates = df["Order Date"].isna().sum()
    if null_dates:
        log.append(f"Dropped {null_dates} rows with unparseable Order Date")
        df = df.dropna(subset=["Order Date"])

    # Drop rows with missing Order ID
    null_ids = df["Order ID"].isna().sum()
    if null_ids:
        log.append(f"Dropped {null_ids} rows with missing Order ID")
        df = df.dropna(subset=["Order ID"])

    # Deduplicate Order IDs (keep first occurrence)
    dup_count = df.duplicated(subset=["Order ID"], keep="first").sum()
    if dup_count:
        log.append(f"Removed {dup_count} duplicate Order IDs (kept first)")
        df = df.drop_duplicates(subset=["Order ID"], keep="first")

    log.append(f"Orders: {original_len} → {len(df)} rows after cleaning")
    return df.reset_index(drop=True), log


def _clean_details(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Clean the Order Details DataFrame.

    Returns the cleaned DataFrame and a list of log messages.
    """
    log: list[str] = []
    original_len = len(df)

    # Strip whitespace from string columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()

    # Coerce numeric columns
    for col in ["Amount", "Profit", "Quantity"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Flag negative Amounts (don't drop — could be returns)
    neg_amounts = (df["Amount"] < 0).sum()
    if neg_amounts:
        log.append(
            f"⚠ {neg_amounts} rows have negative Amount (possible returns, kept)"
        )

    # Drop rows with null Order ID
    null_ids = df["Order ID"].isna().sum()
    if null_ids:
        log.append(f"Dropped {null_ids} rows with missing Order ID")
        df = df.dropna(subset=["Order ID"])

    # Drop rows where all numeric cols are null
    num_null = df[["Amount", "Profit", "Quantity"]].isna().all(axis=1).sum()
    if num_null:
        log.append(f"Dropped {num_null} rows with all-null Amount/Profit/Quantity")
        df = df.dropna(subset=["Amount", "Profit", "Quantity"], how="all")

    log.append(f"Details: {original_len} → {len(df)} rows after cleaning")
    return df.reset_index(drop=True), log


def _clean_targets(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Clean the Sales Target DataFrame.

    Returns the cleaned DataFrame and a list of log messages.
    """
    log: list[str] = []
    original_len = len(df)

    # Strip whitespace from string columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()

    # Ensure date column is datetime
    df["Month of Order Date"] = pd.to_datetime(
        df["Month of Order Date"], errors="coerce"
    )

    # Extract month number for cross-dataset joining
    # (target year is 2026 placeholder; order years are 2018-2019)
    df["Month_Num"] = df["Month of Order Date"].dt.month

    # Coerce Target to numeric
    df["Target"] = pd.to_numeric(df["Target"], errors="coerce")

    null_rows = df[["Month of Order Date", "Target"]].isna().any(axis=1).sum()
    if null_rows:
        log.append(f"Dropped {null_rows} rows with null month/target")
        df = df.dropna(subset=["Month of Order Date", "Target"])

    log.append(f"Targets: {original_len} → {len(df)} rows after cleaning")
    return df.reset_index(drop=True), log


# ── Public API ─────────────────────────────────────────────────────────────

def load_all(
    data_dir: str | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, list[str]]:
    """Load and clean all three datasets.

    Parameters
    ----------
    data_dir : str, optional
        Override the default data directory from CONFIG.

    Returns
    -------
    orders : pd.DataFrame
    details : pd.DataFrame
    targets : pd.DataFrame
    all_logs : list[str]
        Combined cleaning log messages.
    """
    data_dir = data_dir or CONFIG["data_dir"]
    all_logs: list[str] = []

    # Load
    orders_path = _find_file(CONFIG["orders_file"], data_dir)
    details_path = _find_file(CONFIG["details_file"], data_dir)
    targets_path = _find_file(CONFIG["target_file"], data_dir)

    orders_raw = _read_auto(orders_path)
    details_raw = _read_auto(details_path)
    targets_raw = _read_auto(targets_path)

    print(f"  Loaded {orders_path.name}: {orders_raw.shape}")
    print(f"  Loaded {details_path.name}: {details_raw.shape}")
    print(f"  Loaded {targets_path.name}: {targets_raw.shape}")

    # Clean
    orders, logs_o = _clean_orders(orders_raw)
    all_logs.extend(logs_o)

    details, logs_d = _clean_details(details_raw)
    all_logs.extend(logs_d)

    targets, logs_t = _clean_targets(targets_raw)
    all_logs.extend(logs_t)

    return orders, details, targets, all_logs


# ── Standalone execution ───────────────────────────────────────────────────

if __name__ == "__main__":
    orders, details, targets, logs = load_all()
    print("\n=== Data Loading & Cleaning Log ===")
    for msg in logs:
        print(f"  {msg}")
    print(f"\nOrders shape:  {orders.shape}")
    print(f"Details shape: {details.shape}")
    print(f"Targets shape: {targets.shape}")

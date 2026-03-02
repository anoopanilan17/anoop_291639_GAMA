from __future__ import annotations

import pandas as pd
from .utils import to_datetime


def profile_table(df: pd.DataFrame) -> pd.DataFrame:
    """Return basic profiling info: shape, dtypes, null counts."""
    return pd.DataFrame({
        "column": df.columns,
        "dtype": [str(t) for t in df.dtypes],
        "nulls": [int(df[c].isna().sum()) for c in df.columns],
    })


def remove_duplicates(dfs: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Remove row-level duplicates in each dataframe."""
    cleaned = {}
    for name, df in dfs.items():
        cleaned[name] = df.drop_duplicates().copy()
    return cleaned


def fix_dtypes(dfs: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Fix known datatype issues (dates and numerics) based on dataset schema."""
    dfs = {k: v.copy() for k, v in dfs.items()}

    # Dates
    if "registration_date" in dfs["customers"].columns:
        dfs["customers"]["registration_date"] = to_datetime(dfs["customers"]["registration_date"])

    if "order_date" in dfs["orders"].columns:
        dfs["orders"]["order_date"] = to_datetime(dfs["orders"]["order_date"])

    if "review_date" in dfs["reviews"].columns:
        dfs["reviews"]["review_date"] = to_datetime(dfs["reviews"]["review_date"])

    # Numerics
    for col in ["price", "cost"]:
        if col in dfs["products"].columns:
            dfs["products"][col] = pd.to_numeric(dfs["products"][col], errors="coerce")

    for col in ["stock_quantity"]:
        if col in dfs["products"].columns:
            dfs["products"][col] = pd.to_numeric(dfs["products"][col], errors="coerce").astype("Int64")

    for col in ["shipping_cost"]:
        if col in dfs["orders"].columns:
            dfs["orders"][col] = pd.to_numeric(dfs["orders"][col], errors="coerce")

    for col in ["quantity", "discount_percent"]:
        if col in dfs["order_items"].columns:
            dfs["order_items"][col] = pd.to_numeric(dfs["order_items"][col], errors="coerce")

    if "rating" in dfs["reviews"].columns:
        dfs["reviews"]["rating"] = pd.to_numeric(dfs["reviews"]["rating"], errors="coerce")

    return dfs


def handle_nulls(dfs: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Simple beginner-friendly null handling.

    - Keep text columns as-is (nulls allowed)
    - Fill numeric nulls with 0 where appropriate
    - Drop rows that have missing IDs needed for joins
    """
    dfs = {k: v.copy() for k, v in dfs.items()}

    # Drop rows missing IDs for reliable joins
    dfs["customers"] = dfs["customers"].dropna(subset=["customer_id"])
    dfs["products"] = dfs["products"].dropna(subset=["product_id"])
    dfs["orders"] = dfs["orders"].dropna(subset=["order_id", "customer_id"])
    dfs["order_items"] = dfs["order_items"].dropna(subset=["order_id", "product_id"])
    dfs["reviews"] = dfs["reviews"].dropna(subset=["review_id"])

    # Fill numeric nulls
    if "shipping_cost" in dfs["orders"].columns:
        dfs["orders"]["shipping_cost"] = dfs["orders"]["shipping_cost"].fillna(0)

    for col in ["price", "cost"]:
        if col in dfs["products"].columns:
            dfs["products"][col] = dfs["products"][col].fillna(0)

    if "discount_percent" in dfs["order_items"].columns:
        dfs["order_items"]["discount_percent"] = dfs["order_items"]["discount_percent"].fillna(0)

    if "quantity" in dfs["order_items"].columns:
        dfs["order_items"]["quantity"] = dfs["order_items"]["quantity"].fillna(0)

    if "rating" in dfs["reviews"].columns:
        dfs["reviews"]["rating"] = dfs["reviews"]["rating"].fillna(dfs["reviews"]["rating"].median())

    return dfs


def dedupe_orders_by_id(orders: pd.DataFrame) -> pd.DataFrame:
    """If order_id appears multiple times, keep the first occurrence."""
    return orders.sort_values("order_date").drop_duplicates(subset=["order_id"], keep="first")

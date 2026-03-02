from __future__ import annotations

from pathlib import Path
import pandas as pd


REQUIRED_FILES = [
    "customers.csv",
    "products.csv",
    "orders.csv",
    "order_items.csv",
    "reviews.csv",
]


def load_all(data_dir: str | Path) -> dict[str, pd.DataFrame]:
    """Load all required CSVs from data_dir into a dict of DataFrames."""
    data_dir = Path(data_dir)
    missing = [f for f in REQUIRED_FILES if not (data_dir / f).exists()]
    if missing:
        raise FileNotFoundError(
            f"Missing files in {data_dir}: {missing}. Put the CSVs into the data/ folder."
        )

    dfs = {
        "customers": pd.read_csv(data_dir / "customers.csv"),
        "products": pd.read_csv(data_dir / "products.csv"),
        "orders": pd.read_csv(data_dir / "orders.csv"),
        "order_items": pd.read_csv(data_dir / "order_items.csv"),
        "reviews": pd.read_csv(data_dir / "reviews.csv"),
    }
    return dfs

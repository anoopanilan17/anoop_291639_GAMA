from __future__ import annotations

import pandas as pd


def customers_by_state(customers: pd.DataFrame) -> pd.DataFrame:
    return (
        customers["state"]
        .astype(str)
        .value_counts(dropna=False)
        .rename_axis("state")
        .reset_index(name="customers")
    )


def new_customers_per_month(customers: pd.DataFrame) -> pd.DataFrame:
    df = customers.dropna(subset=["registration_date"]).copy()
    df["reg_month"] = df["registration_date"].dt.to_period("M").astype(str)
    return df.groupby("reg_month", as_index=False)["customer_id"].nunique().rename(columns={"customer_id": "new_customers"})


def segment_share(customers: pd.DataFrame) -> pd.DataFrame:
    seg = customers["customer_segment"].astype(str)
    out = seg.value_counts(dropna=False).rename_axis("customer_segment").reset_index(name="customers")
    out["share"] = out["customers"] / out["customers"].sum()
    return out


def repeat_purchasers(sales: pd.DataFrame) -> pd.DataFrame:
    orders_per_cust = sales.groupby("customer_id")["order_id"].nunique()
    repeat_ids = orders_per_cust[orders_per_cust >= 2].index
    return sales[sales["customer_id"].isin(repeat_ids)][["customer_id"]].drop_duplicates()


def avg_time_first_to_second_purchase(sales: pd.DataFrame) -> float:
    df = sales.dropna(subset=["order_date"]).copy()
    df = df.sort_values(["customer_id", "order_date"])
    # For each customer, get first and second order dates
    first_second = df.groupby("customer_id")["order_date"].apply(lambda s: s.iloc[:2].tolist())
    deltas = []
    for _, dates in first_second.items():
        if len(dates) == 2:
            deltas.append((dates[1] - dates[0]).days)
    return float(pd.Series(deltas).mean()) if deltas else 0.0

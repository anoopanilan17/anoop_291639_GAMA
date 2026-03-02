from __future__ import annotations

import pandas as pd


def revenue_by_year(sales: pd.DataFrame) -> pd.DataFrame:
    df = sales.dropna(subset=["order_date"]).copy()
    df["year"] = df["order_date"].dt.year
    return df.groupby("year", as_index=False)["order_total"].sum().rename(columns={"order_total": "revenue"})


def revenue_by_month(sales: pd.DataFrame) -> pd.DataFrame:
    df = sales.dropna(subset=["order_date"]).copy()
    df["year_month"] = df["order_date"].dt.to_period("M").astype(str)
    return df.groupby("year_month", as_index=False)["order_total"].sum().rename(columns={"order_total": "revenue"})


def revenue_growth_yoy(rev_year: pd.DataFrame) -> pd.DataFrame:
    df = rev_year.sort_values("year").copy()
    df["yoy_growth"] = df["revenue"].pct_change()
    return df


def highest_sales_month(rev_month: pd.DataFrame) -> pd.Series:
    return rev_month.sort_values("revenue", ascending=False).iloc[0]


def revenue_by_segment(sales: pd.DataFrame) -> pd.DataFrame:
    if "customer_segment" not in sales.columns:
        return pd.DataFrame()
    return sales.groupby("customer_segment", as_index=False)["order_total"].sum().rename(columns={"order_total": "revenue"})


def top_customers_by_revenue(sales: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    out = sales.groupby(["customer_id", "first_name", "last_name"], as_index=False)["order_total"].sum()
    out = out.rename(columns={"order_total": "revenue"}).sort_values("revenue", ascending=False).head(n)
    return out


def cancellation_rate(orders: pd.DataFrame) -> float:
    status = orders["status"].astype(str).str.lower()
    cancelled = status.str.contains("cancel").sum()
    return cancelled / len(orders) if len(orders) else 0.0


def payment_method_popularity(orders: pd.DataFrame) -> pd.DataFrame:
    return (
        orders["payment_method"]
        .astype(str)
        .value_counts(dropna=False)
        .rename_axis("payment_method")
        .reset_index(name="orders")
    )

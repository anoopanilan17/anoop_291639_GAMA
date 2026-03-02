from __future__ import annotations

import pandas as pd


def cohort_retention(sales: pd.DataFrame) -> pd.DataFrame:
    """Simple cohort retention table:
    - cohort_month: customer's first purchase month
    - order_month: month of each purchase
    - period_number: months since first purchase
    - retention: active customers / cohort size
    """
    df = sales.dropna(subset=["order_date"]).copy()
    df["order_month"] = df["order_date"].dt.to_period("M")
    first = df.groupby("customer_id")["order_month"].min().rename("cohort_month")
    df = df.join(first, on="customer_id")
    df["period_number"] = (df["order_month"] - df["cohort_month"]).apply(lambda p: p.n)

    cohort_counts = (
        df.groupby(["cohort_month", "period_number"])["customer_id"]
        .nunique()
        .reset_index(name="active_customers")
    )
    cohort_sizes = cohort_counts[cohort_counts["period_number"] == 0][["cohort_month", "active_customers"]]
    cohort_sizes = cohort_sizes.rename(columns={"active_customers": "cohort_size"})

    out = cohort_counts.merge(cohort_sizes, on="cohort_month", how="left")
    out["retention_rate"] = out["active_customers"] / out["cohort_size"].replace(0, pd.NA)
    out["cohort_month"] = out["cohort_month"].astype(str)
    return out.sort_values(["cohort_month", "period_number"])


def rfm_table(sales: pd.DataFrame, as_of_date: pd.Timestamp | None = None) -> pd.DataFrame:
    """Compute RFM metrics per customer.
    - Recency: days since last purchase
    - Frequency: number of orders
    - Monetary: total spend (order_total)
    """
    df = sales.dropna(subset=["order_date"]).copy()
    if as_of_date is None:
        as_of_date = df["order_date"].max()

    agg = df.groupby("customer_id").agg(
        last_purchase=("order_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("order_total", "sum"),
    ).reset_index()

    agg["recency_days"] = (as_of_date - agg["last_purchase"]).dt.days
    return agg.drop(columns=["last_purchase"])


def rfm_segment(rfm: pd.DataFrame) -> pd.DataFrame:
    """Beginner-friendly RFM segmentation using quintiles (1-5).
    Higher is better for Frequency/Monetary; lower is better for Recency.
    """
    out = rfm.copy()
    # Recency: smaller is better, so invert the score
    out["R"] = pd.qcut(out["recency_days"].rank(method="first"), 5, labels=[5,4,3,2,1]).astype(int)
    out["F"] = pd.qcut(out["frequency"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
    out["M"] = pd.qcut(out["monetary"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
    out["RFM_Score"] = out["R"] + out["F"] + out["M"]

    def label(score: int) -> str:
        if score >= 13:
            return "Champions"
        if score >= 10:
            return "Loyal"
        if score >= 7:
            return "Potential"
        return "At Risk"

    out["segment"] = out["RFM_Score"].apply(label)
    return out.sort_values("RFM_Score", ascending=False)


def churn_customers(sales: pd.DataFrame, months: int = 6) -> pd.DataFrame:
    """Customers who haven't purchased in `months`+ months."""
    df = sales.dropna(subset=["order_date"]).copy()
    last = df.groupby("customer_id")["order_date"].max().reset_index(name="last_purchase")
    as_of = df["order_date"].max()
    cutoff = as_of - pd.DateOffset(months=months)
    out = last[last["last_purchase"] <= cutoff].copy()
    out["months_inactive"] = ((as_of - out["last_purchase"]).dt.days / 30.0).round(1)
    return out.sort_values("months_inactive", ascending=False)


def product_affinity(order_items_with_products: pd.DataFrame, top_n: int = 50) -> pd.DataFrame:
    """Simple market basket: count product pairs bought in the same order."""
    df = order_items_with_products[["order_id", "product_id", "product_name"]].drop_duplicates().copy()

    # Self-join by order_id to create pairs
    merged = df.merge(df, on="order_id")
    merged = merged[merged["product_id_x"] < merged["product_id_y"]]

    pairs = (
        merged.groupby(["product_id_x", "product_name_x", "product_id_y", "product_name_y"])
        .size()
        .reset_index(name="times_bought_together")
        .sort_values("times_bought_together", ascending=False)
        .head(top_n)
    )
    return pairs

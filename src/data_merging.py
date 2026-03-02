from __future__ import annotations

import pandas as pd


def build_sales_df(
    customers: pd.DataFrame,
    products: pd.DataFrame,
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
) -> pd.DataFrame:
    """Create a complete sales dataframe with order item + product + order + customer fields."""
    # Merge order_items with products for price/cost/category/product_name
    items = order_items.merge(products, on="product_id", how="left")

    # Calculate line total and line profit (after discount)
    disc = items["discount_percent"].fillna(0) / 100.0
    items["line_gross"] = items["price"] * items["quantity"]
    items["line_total"] = items["line_gross"] * (1 - disc)
    items["unit_profit"] = (items["price"] - items["cost"])
    items["line_profit"] = items["unit_profit"] * items["quantity"] * (1 - disc)

    # Aggregate to order level
    order_agg = items.groupby("order_id", as_index=False).agg(
        items_subtotal=("line_total", "sum"),
        items_profit=("line_profit", "sum"),
        total_quantity=("quantity", "sum"),
        avg_discount_percent=("discount_percent", "mean"),
        unique_products=("product_id", "nunique"),
    )

    # Merge orders + customers, then add aggregated metrics
    oc = orders.merge(customers, on="customer_id", how="left")
    sales = oc.merge(order_agg, on="order_id", how="left")

    # Add shipping to total
    sales["shipping_cost"] = sales["shipping_cost"].fillna(0)
    sales["order_total"] = sales["items_subtotal"].fillna(0) + sales["shipping_cost"]

    # Profit margin (order level): profit / order_total
    sales["profit_margin"] = sales["items_profit"].fillna(0) / sales["order_total"].replace(0, pd.NA)

    return sales


def add_customer_features(sales: pd.DataFrame) -> pd.DataFrame:
    """Add customer lifetime value (CLV) and days since registration."""
    df = sales.copy()

    # Days since registration (at order time)
    if "registration_date" in df.columns and "order_date" in df.columns:
        df["days_since_registration"] = (df["order_date"] - df["registration_date"]).dt.days

    # Customer lifetime value: total revenue per customer (using order_total)
    clv = df.groupby("customer_id", as_index=False)["order_total"].sum().rename(columns={"order_total": "clv"})
    df = df.merge(clv, on="customer_id", how="left")
    return df

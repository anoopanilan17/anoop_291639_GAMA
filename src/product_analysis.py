from __future__ import annotations

import pandas as pd


def revenue_by_category(order_items_with_products: pd.DataFrame) -> pd.DataFrame:
    return (
        order_items_with_products.groupby("category", as_index=False)["line_total"].sum()
        .rename(columns={"line_total": "revenue"})
        .sort_values("revenue", ascending=False)
    )


def profit_margin_by_category(order_items_with_products: pd.DataFrame) -> pd.DataFrame:
    grp = order_items_with_products.groupby("category", as_index=False).agg(
        revenue=("line_total", "sum"),
        profit=("line_profit", "sum"),
    )
    grp["profit_margin"] = grp["profit"] / grp["revenue"].replace(0, pd.NA)
    return grp.sort_values("profit_margin", ascending=False)


def best_selling_products(order_items_with_products: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    by_qty = (
        order_items_with_products.groupby(["product_id", "product_name"], as_index=False)["quantity"].sum()
        .sort_values("quantity", ascending=False)
        .head(n)
    )
    by_rev = (
        order_items_with_products.groupby(["product_id", "product_name"], as_index=False)["line_total"].sum()
        .rename(columns={"line_total": "revenue"})
        .sort_values("revenue", ascending=False)
        .head(n)
    )
    by_qty["rank_type"] = "quantity"
    by_rev["rank_type"] = "revenue"
    by_rev = by_rev.rename(columns={"revenue": "value"})
    by_qty = by_qty.rename(columns={"quantity": "value"})
    return pd.concat([by_qty, by_rev], ignore_index=True)


def worst_performing_products(order_items_with_products: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    out = (
        order_items_with_products.groupby(["product_id", "product_name"], as_index=False)["line_total"].sum()
        .rename(columns={"line_total": "revenue"})
        .sort_values("revenue", ascending=True)
        .head(n)
    )
    return out


def products_low_stock(products: pd.DataFrame, threshold: int = 10) -> pd.DataFrame:
    if "stock_quantity" not in products.columns:
        return pd.DataFrame()
    out = products[products["stock_quantity"].fillna(0) <= threshold].copy()
    return out.sort_values("stock_quantity")

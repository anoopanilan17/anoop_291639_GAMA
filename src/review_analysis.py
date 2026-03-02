from __future__ import annotations

import pandas as pd


def avg_rating_by_product(reviews: pd.DataFrame) -> pd.DataFrame:
    return (
        reviews.groupby("product_id", as_index=False)["rating"].mean()
        .rename(columns={"rating": "avg_rating"})
        .sort_values("avg_rating", ascending=False)
    )


def avg_rating_by_category(reviews: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    df = reviews.merge(products[["product_id", "category"]], on="product_id", how="left")
    return (
        df.groupby("category", as_index=False)["rating"].mean()
        .rename(columns={"rating": "avg_rating"})
        .sort_values("avg_rating", ascending=False)
    )


def most_reviewed_products(reviews: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return (
        reviews["product_id"].value_counts()
        .head(n)
        .rename_axis("product_id")
        .reset_index(name="reviews")
    )


def price_rating_correlation(reviews: pd.DataFrame, products: pd.DataFrame) -> float:
    df = reviews.merge(products[["product_id", "price"]], on="product_id", how="left")
    df = df.dropna(subset=["rating", "price"])
    if len(df) < 2:
        return 0.0
    return float(df["price"].corr(df["rating"]))

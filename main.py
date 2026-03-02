from __future__ import annotations

from pathlib import Path
import sys
import pandas as pd

# Allow running as: python main.py
PROJECT_DIR = Path(__file__).parent.resolve()
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from src.data_loader import load_all
from src.data_cleaning import (
    profile_table,
    remove_duplicates,
    fix_dtypes,
    handle_nulls,
    dedupe_orders_by_id,
)
from src.data_merging import build_sales_df, add_customer_features
from src.sales_analysis import (
    revenue_by_year,
    revenue_by_month,
    revenue_growth_yoy,
    highest_sales_month,
    revenue_by_segment,
    top_customers_by_revenue,
    cancellation_rate,
    payment_method_popularity,
)
from src.product_analysis import (
    revenue_by_category,
    profit_margin_by_category,
    best_selling_products,
    worst_performing_products,
    products_low_stock,
)
from src.customer_analysis import (
    customers_by_state,
    new_customers_per_month,
    segment_share,
    repeat_purchasers,
    avg_time_first_to_second_purchase,
)
from src.review_analysis import (
    avg_rating_by_product,
    avg_rating_by_category,
    most_reviewed_products,
    price_rating_correlation,
)
from src.advanced_analytics import (
    cohort_retention,
    rfm_table,
    rfm_segment,
    churn_customers,
    product_affinity,
)
from src.utils import save_df, ensure_dir


def main() -> None:
    data_dir = PROJECT_DIR / "data"
    out_dir = ensure_dir(PROJECT_DIR / "outputs")

    # 1) Load
    dfs = load_all(data_dir)

    # 2) Basic profiling (before cleaning)
    for name, df in dfs.items():
        prof = profile_table(df)
        save_df(prof, out_dir / f"profile_{name}.csv")

    # 3) Clean
    dfs = remove_duplicates(dfs)
    dfs = fix_dtypes(dfs)
    dfs = handle_nulls(dfs)

    # Orders: handle duplicate order_id (keep earliest by date)
    dfs["orders"] = dedupe_orders_by_id(dfs["orders"])

    # 4) Answer key data quality questions
    nulls = pd.DataFrame(
        [{"table": k, "null_values": int(v.isna().sum().sum())} for k, v in dfs.items()]
    )
    save_df(nulls, out_dir / "nulls_by_table.csv")

    dup_orders = int(dfs["orders"]["order_id"].duplicated().sum())
    dup_summary = pd.DataFrame([{"duplicate_order_ids_remaining": dup_orders}])
    save_df(dup_summary, out_dir / "duplicates_summary.csv")

    # Date range
    date_min = dfs["orders"]["order_date"].min()
    date_max = dfs["orders"]["order_date"].max()
    pd.DataFrame([{"min_order_date": date_min, "max_order_date": date_max}]).to_csv(
        out_dir / "date_range.csv", index=False
    )

    # 5) Build sales dataframe + helpful features
    sales = build_sales_df(
        customers=dfs["customers"],
        products=dfs["products"],
        orders=dfs["orders"],
        order_items=dfs["order_items"],
    )
    sales = add_customer_features(sales)

    # Also create an order-items-with-products DF for product-level analysis
    items_wp = dfs["order_items"].merge(dfs["products"], on="product_id", how="left")
    disc = items_wp["discount_percent"].fillna(0) / 100.0
    items_wp["line_total"] = items_wp["price"] * items_wp["quantity"] * (1 - disc)
    items_wp["line_profit"] = (items_wp["price"] - items_wp["cost"]) * items_wp["quantity"] * (1 - disc)

    # 6) Core business questions

    # Average order value
    aov = float(sales["order_total"].mean())
    save_df(pd.DataFrame([{"average_order_value": aov}]), out_dir / "avg_order_value.csv")

    # Highest CLV customer
    top_clv = sales.groupby(["customer_id", "first_name", "last_name"], as_index=False)["order_total"].sum()
    top_clv = top_clv.rename(columns={"order_total": "clv"}).sort_values("clv", ascending=False).head(1)
    save_df(top_clv, out_dir / "highest_clv_customer.csv")

    # Profit margin by category
    save_df(profit_margin_by_category(items_wp), out_dir / "profit_margin_by_category.csv")

    # Revenue analysis
    rev_y = revenue_by_year(sales)
    rev_m = revenue_by_month(sales)
    save_df(rev_y, out_dir / "revenue_by_year.csv")
    save_df(rev_m, out_dir / "revenue_by_month.csv")
    save_df(revenue_growth_yoy(rev_y), out_dir / "revenue_yoy_growth.csv")
    save_df(pd.DataFrame([highest_sales_month(rev_m)]), out_dir / "highest_sales_month.csv")

    # Revenue by segment + top customers
    seg_rev = revenue_by_segment(sales)
    if len(seg_rev):
        save_df(seg_rev, out_dir / "revenue_by_customer_segment.csv")
    save_df(top_customers_by_revenue(sales, n=10), out_dir / "top_customers_by_revenue.csv")

    # Product analysis
    save_df(revenue_by_category(items_wp), out_dir / "revenue_by_category.csv")
    save_df(best_selling_products(items_wp, n=5), out_dir / "best_selling_products_top5.csv")
    save_df(worst_performing_products(items_wp, n=10), out_dir / "worst_products_top10.csv")
    save_df(products_low_stock(dfs["products"], threshold=10), out_dir / "products_low_stock.csv")

    # Customer analysis
    save_df(customers_by_state(dfs["customers"]), out_dir / "customers_by_state.csv")
    save_df(new_customers_per_month(dfs["customers"]), out_dir / "new_customers_per_month.csv")
    save_df(segment_share(dfs["customers"]), out_dir / "customer_segment_share.csv")

    repeats = repeat_purchasers(sales)
    save_df(pd.DataFrame([{"repeat_purchasers": int(len(repeats))}]), out_dir / "repeat_purchasers_count.csv")

    avg_gap = avg_time_first_to_second_purchase(sales)
    save_df(pd.DataFrame([{"avg_days_first_to_second_purchase": avg_gap}]), out_dir / "avg_time_first_to_second_purchase.csv")

    # Behavior
    cancel_rate = cancellation_rate(dfs["orders"])
    save_df(pd.DataFrame([{"cancellation_rate": cancel_rate}]), out_dir / "cancellation_rate.csv")
    save_df(payment_method_popularity(dfs["orders"]), out_dir / "payment_method_popularity.csv")

    avg_discount = float(dfs["order_items"]["discount_percent"].mean())
    save_df(pd.DataFrame([{"avg_discount_percent": avg_discount}]), out_dir / "avg_discount_percent.csv")

    # Reviews
    save_df(avg_rating_by_product(dfs["reviews"]), out_dir / "avg_rating_by_product.csv")
    save_df(avg_rating_by_category(dfs["reviews"], dfs["products"]), out_dir / "avg_rating_by_category.csv")
    save_df(most_reviewed_products(dfs["reviews"], n=10), out_dir / "most_reviewed_products.csv")
    corr = price_rating_correlation(dfs["reviews"], dfs["products"])
    save_df(pd.DataFrame([{"price_rating_correlation": corr}]), out_dir / "price_rating_correlation.csv")

    # Advanced analytics
    save_df(cohort_retention(sales), out_dir / "cohort_retention.csv")
    rfm = rfm_table(sales)
    rfm_seg = rfm_segment(rfm)
    save_df(rfm_seg, out_dir / "rfm_segments.csv")
    save_df(churn_customers(sales, months=6), out_dir / "churn_customers.csv")
    save_df(product_affinity(items_wp, top_n=50), out_dir / "product_affinity_pairs.csv")

    print("Done! Check the outputs/ folder for generated CSV summaries.")


if __name__ == "__main__":
    main()

# E-commerce Sales Analysis & Customer Insights (Pandas)

Analyze multi-year e-commerce sales data to uncover revenue trends, customer behavior, product performance, reviews insights, and advanced analytics (Cohort, RFM, Churn, Product Affinity) — using **pure pandas**.

## Project Structure
```
ecommerce-sales-analytics/
├── data/                 # place the 5 CSVs here (ignored by Git)
├── outputs/              # generated results (ignored by Git)
├── src/                  # reusable modules
├── main.py               # run the pipeline + analyses
├── requirements.txt
├── .gitignore
└── README.md
```

## Dataset Files (place inside `data/`)
- `customers.csv`
- `products.csv`
- `orders.csv`
- `order_items.csv`
- `reviews.csv`

> Note: The `data/` folder is in `.gitignore` to avoid committing large datasets to GitHub.

## Quick Start
### 1) Create and activate a virtual environment (optional but recommended)
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

### 3) Run the project
```bash
python main.py
```

## Outputs
The script writes multiple CSV summaries into `outputs/`, for example:
- `nulls_by_table.csv`, `duplicates_summary.csv`
- `revenue_by_year.csv`, `revenue_by_month.csv`
- `top_customers_by_revenue.csv`, `best_selling_products.csv`
- `profit_margin_by_category.csv`
- `rfm_segments.csv`, `cohort_retention.csv`, `churn_customers.csv`
- `product_affinity_pairs.csv`

## Notes / Assumptions
- **Line total** = `price * quantity * (1 - discount_percent/100)`
- **Line profit** = `(price - cost) * quantity * (1 - discount_percent/100)`
- **Order total** = sum(line totals) + `shipping_cost`
- **Cancellation rate** uses `orders.status` (case-insensitive match containing "cancel")

## GitHub Submission (recommended steps)
1. Create a new GitHub repository (e.g., `ecommerce-sales-analytics`)
2. In this folder:
```bash
git init
git add .
git commit -m "Initial commit - E-commerce Sales Analytics"
git branch -M main
git remote add origin https://github.com/<your-username>/ecommerce-sales-analytics.git
git push -u origin main
```
3. **Do not commit `data/`** (already ignored). Mention in README how to obtain/put data.

## License (optional)
Add an MIT License if required by your submission guidelines.

# E-Commerce Sales Analysis (Olist, Brazil)

End-to-end analysis of ~100k real orders from Olist, a Brazilian online marketplace (2016–2018).
The project answers typical business questions with **SQL**, cleans data and builds a
customer cohort analysis in **Python (pandas)**, and presents the results as charts and a dashboard.

## Business questions
1. How does revenue change month to month, and what is the average order value?
2. Which product categories and regions bring the most revenue?
3. How many customers come back to buy again (repeat rate, cohort retention)?
4. Does late delivery hurt customer reviews?
5. How do customers pay?

## Key findings
<!-- After running the analysis, copy the bullets from output/summary.md here
     and add 2-3 recommendations in your own words. -->
- ...

**Recommendations**
- ...

## Charts
| | |
|---|---|
| ![Monthly revenue](output/01_monthly_revenue.png) | ![Top categories](output/02_top_categories.png) |
| ![Revenue by state](output/03_revenue_by_state.png) | ![Late delivery vs reviews](output/04_delivery_vs_review.png) |

![Cohort retention](output/05_cohort_retention.png)

**Interactive dashboard:** [Looker Studio link](#) <!-- add your link -->

## Project structure
```
data/            raw Olist CSV files (not in git)
sql/queries.sql  business questions in SQL (SQLite)
src/analysis.py  cleaning -> SQLite -> queries -> cohorts -> charts -> summary
output/          result tables (CSV), charts (PNG), summary.md
```

## How to run
1. Download the dataset from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and unzip the CSV files into `data/`.
2. Install and run:
   ```bash
   pip install -r requirements.txt
   python src/analysis.py
   ```

## Data cleaning steps
- Removed exact duplicate rows in every table.
- Parsed all date columns; invalid dates become missing values.
- Kept one (latest) review per order.
- Filled missing product categories with `unknown` and translated categories to English.
- Revenue counts only `delivered` orders; repeat customers use `customer_unique_id` (one real person can have several `customer_id`s).

## Tools
Python (pandas, matplotlib), SQL (SQLite), Looker Studio.

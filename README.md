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
- **Revenue:** 15.4M BRL from 96,478 delivered orders (Sep 2016 to Aug 2018), average order value **159.83 BRL**.
- **Growth:** monthly revenue grew from about 127k BRL (Jan 2017) to over 1M BRL in 2018, then plateaued at 1.0 to 1.1M per month.
- **Peak:** November 2017 (Black Friday) was the best month with **1.15M BRL**.
- **Categories:** health & beauty (1.23M BRL), watches & gifts (1.17M) and bed, bath & table (1.02M) lead. Watches & gifts has the highest average item price (199 BRL).
- **Retention is the biggest problem:** only **3.0%** of 93,358 customers ever placed a second order, and fewer than 1% of each monthly cohort buys again in any later month.
- **Geography:** São Paulo state brings **37.4%** of revenue; the top 3 states (SP, RJ, MG) bring over 60%.
- **Delivery drives satisfaction:** 8% of orders arrived late, and they average **2.57** stars vs **4.29** for on-time orders.
- **Payments:** 75% of orders are paid by credit card, on average in 3.5 installments; boleto (bank slip) is second with 19%.

**Recommendations**
1. **Invest in repeat purchases.** With a 3% repeat rate, even small gains matter: post-purchase emails, discounts on the second order and a loyalty program.
2. **Cut late deliveries.** Late orders lose about 1.7 stars on average. Set more realistic delivery estimates and monitor sellers and carriers with high late rates.
3. **Plan for seasonal peaks.** Prepare stock, logistics and marketing for Black Friday, the strongest month of the year.
4. **Grow outside São Paulo.** Revenue is concentrated in the Southeast; targeted campaigns and faster shipping could unlock other regions.

## Charts
| | |
|---|---|
| ![Monthly revenue](output/01_monthly_revenue.png) | ![Top categories](output/02_top_categories.png) |
| ![Revenue by state](output/03_revenue_by_state.png) | ![Late delivery vs reviews](output/04_delivery_vs_review.png) |

![Cohort retention](output/05_cohort_retention.png)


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

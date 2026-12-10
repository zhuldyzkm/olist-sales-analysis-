"""Olist e-commerce sales analysis.

Steps:
  1. Load and clean the raw Olist CSV files.
  2. Load them into SQLite and run the business queries from sql/queries.sql.
  3. Build a monthly customer cohort retention table.
  4. Save tables (CSV), charts (PNG) and a short summary (Markdown) to output/.

Usage:
    python src/analysis.py --data data --out output
"""
from __future__ import annotations

import argparse
import re
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

FILES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
}

DATE_COLS = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_items": ["shipping_limit_date"],
    "reviews": ["review_creation_date", "review_answer_timestamp"],
}

COLOR = "#2b6cb0"


# ---------------------------------------------------------------- 1. cleaning
def load_and_clean(data_dir: Path) -> dict[str, pd.DataFrame]:
    tables: dict[str, pd.DataFrame] = {}
    report = []
    for name, fname in FILES.items():
        df = pd.read_csv(data_dir / fname, encoding="utf-8-sig")
        n_raw = len(df)
        df.columns = [c.strip().lower() for c in df.columns]
        df = df.drop_duplicates()
        for col in DATE_COLS.get(name, []):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        for col in df.select_dtypes("object").columns:
            df[col] = df[col].str.strip()
        tables[name] = df
        report.append((name, n_raw, n_raw - len(df)))

    # Reviews: one order can have several reviews -> keep the latest one
    r = tables["reviews"]
    if "review_answer_timestamp" in r.columns:
        r = r.sort_values("review_answer_timestamp")
    tables["reviews"] = r.drop_duplicates("order_id", keep="last")

    # Products: missing category -> 'unknown'
    tables["products"]["product_category_name"] = (
        tables["products"]["product_category_name"].fillna("unknown")
    )

    print("Loaded tables (rows, duplicates removed):")
    for name, n, d in report:
        print(f"  {name:<22} {n:>8}  -{d}")
    return tables


# ------------------------------------------------------------------- 2. SQL
def to_sqlite(tables: dict[str, pd.DataFrame]) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    for name, df in tables.items():
        out = df.copy()
        for col in out.select_dtypes("datetime").columns:
            out[col] = out[col].dt.strftime("%Y-%m-%d %H:%M:%S")
        out.to_sql(name, con, index=False)
    return con


def read_queries(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def run_queries(con: sqlite3.Connection, sql_path: Path) -> dict[str, pd.DataFrame]:
    return {name: pd.read_sql_query(q, con) for name, q in read_queries(sql_path).items()}


# --------------------------------------------------------------- 3. cohorts
def cohort_retention(tables: dict[str, pd.DataFrame], max_months: int = 6) -> pd.DataFrame:
    """% of customers from each first-purchase month who bought again N months later."""
    o = tables["orders"]
    o = o[o["order_status"] == "delivered"].merge(
        tables["customers"][["customer_id", "customer_unique_id"]], on="customer_id"
    )
    o["order_month"] = o["order_purchase_timestamp"].dt.to_period("M")
    o["cohort"] = o.groupby("customer_unique_id")["order_month"].transform("min")
    o["month_n"] = (o["order_month"] - o["cohort"]).apply(lambda x: x.n)
    counts = (
        o.groupby(["cohort", "month_n"])["customer_unique_id"].nunique().unstack(fill_value=0)
    )
    retention = counts.div(counts[0], axis=0) * 100
    cols = [c for c in range(0, max_months + 1) if c in retention.columns]
    return retention[cols].round(2)


# ---------------------------------------------------------------- 4. charts
def save_charts(res: dict[str, pd.DataFrame], retention: pd.DataFrame, out: Path) -> None:
    plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False})

    m = res["monthly_revenue"]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(m["month"], m["revenue"] / 1000, color=COLOR, marker="o", ms=3)
    ax.set_title("Monthly revenue (delivered orders), thousand BRL")
    ax.tick_params(axis="x", rotation=60, labelsize=8)
    fig.tight_layout()
    fig.savefig(out / "01_monthly_revenue.png")
    plt.close(fig)

    c = res["top_categories"].iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(c["category"], c["revenue"] / 1000, color=COLOR)
    ax.set_title("Top 10 categories by revenue, thousand BRL")
    fig.tight_layout()
    fig.savefig(out / "02_top_categories.png")
    plt.close(fig)

    s = res["revenue_by_state"].iloc[::-1]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.barh(s["state"], s["revenue"] / 1000, color=COLOR)
    ax.set_title("Top 10 states by revenue, thousand BRL")
    fig.tight_layout()
    fig.savefig(out / "03_revenue_by_state.png")
    plt.close(fig)

    d = res["delivery_vs_review"]
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.bar(d["delivery"], d["avg_review_score"], color=["#c53030" if x == "late" else COLOR for x in d["delivery"]])
    ax.set_ylim(0, 5)
    ax.set_title("Average review score: late vs on-time")
    for i, v in enumerate(d["avg_review_score"]):
        ax.text(i, v + 0.08, f"{v:.2f}", ha="center")
    fig.tight_layout()
    fig.savefig(out / "04_delivery_vs_review.png")
    plt.close(fig)

    r = retention.drop(columns=[0], errors="ignore")
    if not r.empty:
        fig, ax = plt.subplots(figsize=(8, max(4, 0.3 * len(r))))
        im = ax.imshow(r.values, cmap="Blues", aspect="auto")
        ax.set_xticks(range(len(r.columns)), [f"+{c}" for c in r.columns])
        ax.set_yticks(range(len(r.index)), [str(i) for i in r.index], fontsize=7)
        ax.set_xlabel("Months after first purchase")
        ax.set_title("Cohort retention, % of customers buying again")
        fig.colorbar(im, ax=ax)
        fig.tight_layout()
        fig.savefig(out / "05_cohort_retention.png")
        plt.close(fig)


# --------------------------------------------------------------- 5. summary
def write_summary(res: dict[str, pd.DataFrame], retention: pd.DataFrame, out: Path) -> str:
    m = res["monthly_revenue"]
    top = res["top_categories"].iloc[0]
    rep = res["repeat_customers"].iloc[0]
    st = res["revenue_by_state"]
    dv = res["delivery_vs_review"].set_index("delivery")["avg_review_score"]
    pay = res["payment_types"]
    best = m.loc[m["revenue"].idxmax()]
    m1 = retention[1].mean() if 1 in retention.columns else float("nan")
    state_share = 100 * st.iloc[0]["revenue"] / m["revenue"].sum()

    lines = [
        "# Key findings (generated automatically)",
        "",
        f"- **Revenue:** {m['revenue'].sum():,.0f} BRL from {m['orders'].sum():,} delivered orders "
        f"({m['month'].iloc[0]} to {m['month'].iloc[-1]}). Average order value: "
        f"{m['revenue'].sum() / m['orders'].sum():,.2f} BRL.",
        f"- **Best month:** {best['month']} with {best['revenue']:,.0f} BRL.",
        f"- **Top category:** {top['category']} ({top['revenue']:,.0f} BRL).",
        f"- **Repeat customers:** only {rep['repeat_rate_pct']}% of customers ordered more than once; "
        f"on average {m1:.2f}% of a cohort buys again in the following month.",
        f"- **Geography:** {st.iloc[0]['state']} brings {state_share:.1f}% of revenue.",
    ]
    if {"late", "on time"} <= set(dv.index):
        lines.append(
            f"- **Delivery:** late orders get an average review of {dv['late']:.2f} vs "
            f"{dv['on time']:.2f} for on-time orders."
        )
    lines.append(
        f"- **Payments:** most orders are paid by {pay.iloc[0]['payment_type']} "
        f"({100 * pay.iloc[0]['orders'] / pay['orders'].sum():.0f}% of orders)."
    )
    text = "\n".join(lines) + "\n"
    (out / "summary.md").write_text(text, encoding="utf-8")
    return text


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    ap.add_argument("--out", type=Path, default=ROOT / "output")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    tables = load_and_clean(args.data)
    con = to_sqlite(tables)
    res = run_queries(con, ROOT / "sql" / "queries.sql")
    for name, df in res.items():
        df.to_csv(args.out / f"{name}.csv", index=False)
    retention = cohort_retention(tables)
    retention.to_csv(args.out / "cohort_retention.csv")
    save_charts(res, retention, args.out)
    print()
    print(write_summary(res, retention, args.out))
    print(f"Tables, charts and summary saved to {args.out}")


if __name__ == "__main__":
    main()

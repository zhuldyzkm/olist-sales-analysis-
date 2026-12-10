-- Olist E-Commerce: business questions in SQL (SQLite dialect)
-- Each query starts with a "-- name: <id>" line so analysis.py can run it.

-- name: monthly_revenue
-- Revenue, orders and average order value by month (delivered orders only)
SELECT strftime('%Y-%m', o.order_purchase_timestamp) AS month,
       COUNT(DISTINCT o.order_id)                     AS orders,
       ROUND(SUM(i.price + i.freight_value), 2)       AS revenue,
       ROUND(SUM(i.price + i.freight_value) * 1.0
             / COUNT(DISTINCT o.order_id), 2)         AS avg_order_value
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;

-- name: top_categories
-- Top 10 product categories by revenue
SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
       COUNT(DISTINCT i.order_id)      AS orders,
       ROUND(SUM(i.price), 2)          AS revenue,
       ROUND(AVG(i.price), 2)          AS avg_item_price
FROM order_items i
JOIN orders o      ON o.order_id = i.order_id AND o.order_status = 'delivered'
LEFT JOIN products p ON p.product_id = i.product_id
LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name
GROUP BY category
ORDER BY revenue DESC
LIMIT 10;

-- name: repeat_customers
-- Share of customers who ordered more than once (customer_unique_id = real person)
WITH per_customer AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS n_orders
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT COUNT(*)                                        AS customers,
       SUM(n_orders > 1)                               AS repeat_customers,
       ROUND(100.0 * SUM(n_orders > 1) / COUNT(*), 2)  AS repeat_rate_pct
FROM per_customer;

-- name: revenue_by_state
-- Top 10 customer states by revenue
SELECT c.customer_state AS state,
       COUNT(DISTINCT o.order_id)                AS orders,
       ROUND(SUM(i.price + i.freight_value), 2)  AS revenue
FROM orders o
JOIN customers c   ON c.customer_id = o.customer_id
JOIN order_items i ON i.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY state
ORDER BY revenue DESC
LIMIT 10;

-- name: delivery_vs_review
-- Does late delivery hurt review scores?
SELECT CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
            THEN 'late' ELSE 'on time' END AS delivery,
       COUNT(*)                     AS orders,
       ROUND(AVG(r.review_score), 2) AS avg_review_score
FROM orders o
JOIN reviews r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery;

-- name: payment_types
-- Payment methods: share of orders and average installments
SELECT payment_type,
       COUNT(DISTINCT order_id)                 AS orders,
       ROUND(SUM(payment_value), 2)             AS total_paid,
       ROUND(AVG(payment_installments), 2)      AS avg_installments
FROM payments
GROUP BY payment_type
ORDER BY orders DESC;

# Cart2Insights - Dashboard SQL Queries
# Database: PostgreSQL
#
# Import in app.py:
#     from queries import Q, BUSINESS_QUESTIONS
#
# These queries use the PostgreSQL table names loaded by the SQL notebook:
# customers, orders, order_items, order_payments, order_reviews,
# products, sellers, product_category_translation, geolocation.

Q = {}

# ---------------------------------------------------------------------
# BUSINESS OVERVIEW
# ---------------------------------------------------------------------

Q["overview"] = """
SELECT
    (SELECT COALESCE(SUM(oi.price), 0)
     FROM order_items oi
     JOIN orders o USING (order_id)
     WHERE o.order_status NOT IN ('canceled', 'unavailable')) AS revenue,

    (SELECT COUNT(*) FROM orders) AS orders,

    (SELECT COUNT(DISTINCT customer_unique_id)
     FROM customers) AS customers,

    (SELECT COUNT(*) FROM sellers) AS sellers,

    (SELECT COALESCE(
        SUM(oi.price) / NULLIF(COUNT(DISTINCT o.order_id), 0), 0)
     FROM order_items oi
     JOIN orders o USING (order_id)
     WHERE o.order_status NOT IN ('canceled', 'unavailable')) AS aov,

    (SELECT ROUND(AVG(review_score)::numeric, 2)
     FROM order_reviews
     WHERE review_score BETWEEN 1 AND 5) AS rating;
"""

# ---------------------------------------------------------------------
# SALES ANALYSIS
# ---------------------------------------------------------------------


Q["monthly"] = """
SELECT
    DATE_TRUNC(
        'month',
        o.order_purchase_timestamp::timestamp
    )::date AS month,
    ROUND(SUM(oi.price)::numeric, 2) AS revenue
FROM orders o
JOIN order_items oi USING (order_id)
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY 1
ORDER BY 1;
"""


Q["category"] = """
SELECT
    COALESCE(p.product_category_name, 'Uncategorized') AS category,
    ROUND(SUM(oi.price)::numeric, 2) AS revenue
FROM order_items oi
JOIN products p USING (product_id)
JOIN orders o USING (order_id)
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY 1
ORDER BY revenue DESC
LIMIT 15;
"""

Q["products"] = """
SELECT
    oi.product_id,
    COALESCE(p.product_category_name, 'Uncategorized') AS category,
    COUNT(*) AS units_sold
FROM order_items oi
JOIN products p USING (product_id)
JOIN orders o USING (order_id)
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY 1, 2
ORDER BY units_sold DESC
LIMIT 15;
"""

Q["location"] = """
SELECT
    c.customer_state AS state,
    ROUND(SUM(oi.price)::numeric, 2) AS revenue,
    COUNT(DISTINCT o.order_id) AS orders
FROM orders o
JOIN customers c USING (customer_id)
JOIN order_items oi USING (order_id)
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY 1
ORDER BY revenue DESC;
"""

# ---------------------------------------------------------------------
# CUSTOMER ANALYSIS
# ---------------------------------------------------------------------

Q["customers"] = """
SELECT
    customer_state AS state,
    COUNT(DISTINCT customer_unique_id) AS customers
FROM customers
GROUP BY 1
ORDER BY customers DESC;
"""

Q["repeat"] = """
WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS total_orders
    FROM customers c
    JOIN orders o USING (customer_id)
    GROUP BY 1
)
SELECT
    CASE
        WHEN total_orders > 1 THEN 'Repeat Customer'
        ELSE 'One-Time Customer'
    END AS customer_type,
    COUNT(*) AS customers
FROM customer_orders
GROUP BY 1
ORDER BY 1;
"""

Q["spending"] = """
SELECT
    c.customer_city AS city,
    c.customer_state AS state,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(SUM(oi.price)::numeric, 2) AS spending
FROM customers c
JOIN orders o USING (customer_id)
JOIN order_items oi USING (order_id)
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY c.customer_unique_id, c.customer_city, c.customer_state
ORDER BY spending DESC
LIMIT 20;
"""

# ---------------------------------------------------------------------
# SELLER AND PRODUCT ANALYSIS
# ---------------------------------------------------------------------

Q["sellers"] = """
SELECT
    s.seller_city AS city,
    s.seller_state AS state,
    COUNT(DISTINCT oi.order_id) AS orders,
    ROUND(SUM(oi.price)::numeric, 2) AS revenue
FROM sellers s
JOIN order_items oi USING (seller_id)
JOIN orders o USING (order_id)
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY s.seller_id, s.seller_city, s.seller_state
ORDER BY revenue DESC
LIMIT 15;
"""

# ---------------------------------------------------------------------
# DELIVERY ANALYSIS
# ---------------------------------------------------------------------


Q["delivery"] = """
SELECT
    CASE
        WHEN order_delivered_customer_date IS NULL
          OR order_estimated_delivery_date IS NULL
        THEN 'Unknown'

        WHEN order_delivered_customer_date::timestamp
             <= order_estimated_delivery_date::timestamp
        THEN 'On Time'

        ELSE 'Delayed'
    END AS delivery_status,

    COUNT(*) AS orders,

    ROUND(
        AVG(
            EXTRACT(
                EPOCH FROM (
                    order_delivered_customer_date::timestamp
                    - order_purchase_timestamp::timestamp
                )
            ) / 86400
        )::numeric,
        2
    ) AS average_days

FROM orders
WHERE order_status = 'delivered'
GROUP BY 1
ORDER BY 1;
"""



Q["delivery_location"] = """
SELECT
    c.customer_state AS state,
    COUNT(*) AS delivered_orders,

    ROUND(
        AVG(
            EXTRACT(
                EPOCH FROM (
                    o.order_delivered_customer_date::timestamp
                    - o.order_purchase_timestamp::timestamp
                )
            ) / 86400
        )::numeric,
        2
    ) AS average_days

FROM orders o
JOIN customers c USING (customer_id)

WHERE o.order_status = 'delivered'
AND o.order_delivered_customer_date IS NOT NULL

GROUP BY 1
ORDER BY average_days;
"""


# ---------------------------------------------------------------------
# CUSTOMER EXPERIENCE
# ---------------------------------------------------------------------

Q["delay_review"] = """
SELECT
    CASE
        WHEN o.order_delivered_customer_date <=
             o.order_estimated_delivery_date
            THEN 'On Time'
        ELSE 'Delayed'
    END AS delivery_status,
    ROUND(AVG(r.review_score)::numeric, 2) AS average_rating,
    COUNT(DISTINCT r.review_id) AS reviews
FROM orders o
JOIN order_reviews r USING (order_id)
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
  AND r.review_score BETWEEN 1 AND 5
GROUP BY 1
ORDER BY 1;
"""

Q["reviews"] = """
SELECT
    review_score,
    COUNT(*) AS reviews
FROM order_reviews
WHERE review_score BETWEEN 1 AND 5
GROUP BY 1
ORDER BY 1;
"""

Q["review_category"] = """
WITH order_category_reviews AS (
    SELECT DISTINCT
        r.review_id,
        r.review_score,
        COALESCE(p.product_category_name, 'Uncategorized') AS category
    FROM order_reviews r
    JOIN order_items oi USING (order_id)
    JOIN products p USING (product_id)
    WHERE r.review_score BETWEEN 1 AND 5
)
SELECT
    category,
    ROUND(AVG(review_score)::numeric, 2) AS rating,
    COUNT(DISTINCT review_id) AS reviews
FROM order_category_reviews
GROUP BY 1
HAVING COUNT(DISTINCT review_id) >= 10
ORDER BY rating DESC
LIMIT 15;
"""

# ---------------------------------------------------------------------
# SQL BUSINESS QUESTIONS
# ---------------------------------------------------------------------

BUSINESS_QUESTIONS = {
    "1. What is the monthly revenue trend?": {
        "concept": "GROUP BY, ORDER BY, JOIN, Aggregation",
        "explanation": "Calculate monthly revenue to understand sales trends.",
        "sql": """
SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp)::date AS month,
    ROUND(SUM(oi.price)::numeric, 2) AS revenue
FROM orders o
JOIN order_items oi USING (order_id)
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY 1
ORDER BY 1;
""",
    },

    "2. What are the top 10 product categories by revenue?": {
        "concept": "GROUP BY, ORDER BY, JOIN, Aggregation",
        "explanation": "Identify the product categories generating the highest revenue.",
        "sql": """
SELECT
    COALESCE(p.product_category_name, 'Uncategorized') AS category,
    ROUND(SUM(oi.price)::numeric, 2) AS revenue
FROM order_items oi
JOIN products p USING (product_id)
JOIN orders o USING (order_id)
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY 1
ORDER BY revenue DESC
LIMIT 10;
""",
    },

    "3. Which customer states generate the highest revenue?": {
        "concept": "JOIN, GROUP BY, ORDER BY, Aggregation",
        "explanation": "Find the geographical areas contributing the most sales.",
        "sql": """
SELECT
    c.customer_state,
    ROUND(SUM(oi.price)::numeric, 2) AS revenue
FROM orders o
JOIN customers c USING (customer_id)
JOIN order_items oi USING (order_id)
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY 1
ORDER BY revenue DESC;
""",
    },

    "4. Who are the repeat customers?": {
        "concept": "GROUP BY, HAVING, JOIN",
        "explanation": "Find customers who have placed more than one order.",
        "sql": """
SELECT
    c.customer_unique_id,
    COUNT(DISTINCT o.order_id) AS total_orders
FROM customers c
JOIN orders o USING (customer_id)
GROUP BY c.customer_unique_id
HAVING COUNT(DISTINCT o.order_id) > 1
ORDER BY total_orders DESC;
""",
    },

    "5. Which payment method is most popular?": {
        "concept": "GROUP BY, ORDER BY, Aggregation",
        "explanation": "Compare payment methods based on usage and total payment value.",
        "sql": """
SELECT
    payment_type,
    COUNT(*) AS payment_count,
    ROUND(SUM(payment_value)::numeric, 2) AS total_payment
FROM order_payments
GROUP BY payment_type
ORDER BY payment_count DESC;
""",
    },

    "6. What is the average delivery time?": {
        "concept": "SELECT, WHERE, Aggregation",
        "explanation": "Calculate the average number of days taken to deliver orders.",
        "sql": """
SELECT
    ROUND(AVG(EXTRACT(EPOCH FROM (
        order_delivered_customer_date::timestamp - order_purchase_timestamp
    )) / 86400)::numeric, 2) AS average_delivery_days
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL;
""",
    },

    "7. Does delayed delivery affect customer ratings?": {
        "concept": "CASE, JOIN, GROUP BY, Aggregation",
        "explanation": "Compare average review scores for delayed and on-time orders.",
        "sql": """
SELECT
    CASE
        WHEN o.order_delivered_customer_date >
             o.order_estimated_delivery_date
            THEN 'Delayed'
        ELSE 'On Time'
    END AS delivery_status,
    ROUND(AVG(r.review_score)::numeric, 2) AS average_rating,
    COUNT(DISTINCT r.review_id) AS reviews
FROM orders o
JOIN order_reviews r USING (order_id)
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_estimated_delivery_date IS NOT NULL
  AND r.review_score BETWEEN 1 AND 5
GROUP BY 1
ORDER BY 1;
""",
    },

    "8. Which customers spend more than average?": {
        "concept": "CTE, Subquery, JOIN, Aggregation",
        "explanation": "Find the top customers whose spending exceeds average customer spending.",
        "sql": """
WITH customer_spending AS (
    SELECT
        c.customer_unique_id,
        SUM(oi.price) AS total_spending
    FROM customers c
    JOIN orders o USING (customer_id)
    JOIN order_items oi USING (order_id)
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY c.customer_unique_id
)
SELECT
    customer_unique_id,
    ROUND(total_spending::numeric, 2) AS total_spending
FROM customer_spending
WHERE total_spending > (
    SELECT AVG(total_spending)
    FROM customer_spending
)
ORDER BY total_spending DESC
LIMIT 10;
""",
    },

    "9. What is the monthly revenue ranking?": {
        "concept": "CTE, Window Function, GROUP BY",
        "explanation": "Rank months based on their revenue using RANK().",
        "sql": """
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', o.order_purchase_timestamp)::date AS month,
        SUM(oi.price) AS revenue
    FROM orders o
    JOIN order_items oi USING (order_id)
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY 1
)
SELECT
    month,
    ROUND(revenue::numeric, 2) AS revenue,
    RANK() OVER (ORDER BY revenue DESC) AS revenue_rank
FROM monthly_revenue
ORDER BY month;
""",
    },

    "10. Who are the top 10 sellers by revenue?": {
        "concept": "CTE, Window Function, JOIN, Aggregation",
        "explanation": "Rank sellers according to their generated revenue.",
        "sql": """
WITH seller_revenue AS (
    SELECT
        s.seller_id,
        s.seller_city,
        s.seller_state,
        SUM(oi.price) AS revenue
    FROM sellers s
    JOIN order_items oi USING (seller_id)
    JOIN orders o USING (order_id)
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY s.seller_id, s.seller_city, s.seller_state
),
ranked_sellers AS (
    SELECT
        *,
        RANK() OVER (ORDER BY revenue DESC) AS seller_rank
    FROM seller_revenue
)
SELECT
    seller_city,
    seller_state,
    ROUND(revenue::numeric, 2) AS revenue,
    seller_rank
FROM ranked_sellers
ORDER BY seller_rank
LIMIT 10;
""",
    },
}

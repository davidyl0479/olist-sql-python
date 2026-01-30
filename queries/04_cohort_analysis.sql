WITH first_purchase AS (
    -- Calculate the first purchase month for each unique customer
    SELECT
        c.customer_unique_id,
        MIN(DATE_TRUNC('month', o.order_purchase_timestamp))::DATE AS first_purchase_month
    FROM
        orders o
    INNER JOIN
        customers c ON o.customer_id = c.customer_id
    WHERE
        o.order_status = 'delivered' AND o.order_purchase_timestamp >= '2017-01-01'
    GROUP BY
        1
    ORDER BY
        1
),
cohort_size AS (
    SELECT
        first_purchase_month,
        COUNT(*) AS initial_users
    FROM first_purchase
    GROUP BY 1
),
user_activity AS (
    SELECT
        c.customer_unique_id,
        fp.first_purchase_month,
        DATE_TRUNC('month', o.order_purchase_timestamp)::DATE AS purchase_month
    FROM
        orders o
    INNER JOIN
        customers c ON o.customer_id = c.customer_id
    INNER JOIN
        first_purchase fp ON c.customer_unique_id = fp.customer_unique_id
    WHERE
        o.order_status = 'delivered' 
        AND o.order_purchase_timestamp >= '2017-01-01'
)
SELECT
    ua.first_purchase_month,
    cs.initial_users,
    (DATE_PART('year', purchase_month) - DATE_PART('year', ua.first_purchase_month)) * 12 +
    (DATE_PART('month', purchase_month) - DATE_PART('month', ua.first_purchase_month)) AS month_number,
    COUNT(DISTINCT ua.customer_unique_id) AS active_users,
    ROUND((COUNT(DISTINCT ua.customer_unique_id)::NUMERIC / cs.initial_users) * 100, 2) AS retention_rate
FROM
    user_activity ua
JOIN
    cohort_size cs ON ua.first_purchase_month = cs.first_purchase_month
GROUP BY
    1, 2, 3
ORDER BY
    1, 3;
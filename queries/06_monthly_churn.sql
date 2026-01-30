-- Calculate Monthly Churn Rate
-- Definition: Percentage of users active in Month T-1 who did NOT purchase in Month T

WITH monthly_users AS (
    -- Identify which users were active in which month
    SELECT DISTINCT
        DATE_TRUNC('month', o.order_purchase_timestamp)::DATE AS month,
        c.customer_unique_id
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    AND o.order_purchase_timestamp >= '2017-01-01'
    AND o.order_purchase_timestamp < '2018-09-01' -- Exclude incomplete final month
)
SELECT
    (prev.month + INTERVAL '1 month')::DATE AS month,
    COUNT(DISTINCT prev.customer_unique_id) AS users_last_month,
    COUNT(DISTINCT curr.customer_unique_id) AS retained_users,
    COUNT(DISTINCT prev.customer_unique_id) - COUNT(DISTINCT curr.customer_unique_id) AS lost_users,
    ROUND(
        (COUNT(DISTINCT prev.customer_unique_id) - COUNT(DISTINCT curr.customer_unique_id))::NUMERIC / 
        NULLIF(COUNT(DISTINCT prev.customer_unique_id), 0) * 100
    , 2) AS churn_rate_pct
FROM
    monthly_users prev
LEFT JOIN
    monthly_users curr ON prev.customer_unique_id = curr.customer_unique_id
    AND curr.month = prev.month + INTERVAL '1 month'
GROUP BY
    prev.month
ORDER BY
    month;

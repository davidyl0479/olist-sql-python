-- Calculate monthly revenue for delivered orders
-- Calculate monthly revenue and 3-month moving average for delivered orders
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', o.order_purchase_timestamp)::DATE AS month,
        SUM(p.payment_value) AS total_revenue
    FROM
        orders o
    INNER JOIN
        order_payments p ON o.order_id = p.order_id
    WHERE
        o.order_status = 'delivered'
        -- Filter out 2016 data as it is sparse/incomplete
        -- No november data and only a few orders in december
        AND o.order_purchase_timestamp >= '2017-01-01'
    GROUP BY
        1
)
SELECT
    month,
    total_revenue,
    AVG(total_revenue) OVER (
        ORDER BY month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS moving_avg_revenue
FROM
    monthly_revenue
ORDER BY
    month;
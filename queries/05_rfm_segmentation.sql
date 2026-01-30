-- Calculate RFM (Recency, Frequency, Monetary) metrics for each customer
WITH max_date_cte AS (
    -- Find the latest order date in the entire dataset to use as a reference point
    SELECT MAX(order_purchase_timestamp) AS max_date FROM orders
),
rfm_metrics AS (
    SELECT
        c.customer_unique_id,
        -- Recency: Days between the dataset's max date and the customer's last purchase
        (md.max_date::DATE - MAX(o.order_purchase_timestamp)::DATE) AS recency,
        -- Frequency: Count of unique orders
        COUNT(DISTINCT o.order_id) AS frequency,
        -- Monetary: Sum of all payments
        SUM(p.payment_value) AS monetary
    FROM
        customers c
    INNER JOIN
        orders o ON c.customer_id = o.customer_id
    INNER JOIN
        order_payments p ON o.order_id = p.order_id
    CROSS JOIN
        max_date_cte md
    WHERE
        o.order_status = 'delivered'
    GROUP BY
        c.customer_unique_id, md.max_date
)
SELECT
    customer_unique_id,
    recency,
    frequency,
    monetary,
    CASE
        WHEN NTILE(3) OVER (ORDER BY monetary ASC) = 1 THEN 'Bronze'
        WHEN NTILE(3) OVER (ORDER BY monetary ASC) = 2 THEN 'Silver'
        ELSE 'Gold'
    END AS monetary_segment,
    CASE 
        WHEN recency < 90 AND frequency > 1 THEN 'Loyal Active User'
        WHEN recency > 365 THEN 'Churned'
        ELSE 'Standard'
    END AS behavior_segment
FROM
    rfm_metrics
ORDER BY
    frequency DESC;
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
ORDER BY
    month;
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
)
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
    AND c.customer_unique_id IN (
        SELECT c2.customer_unique_id
        FROM customers c2
        JOIN orders o2 ON c2.customer_id = o2.customer_id
        WHERE o2.order_status = 'delivered' AND o2.order_purchase_timestamp >= '2017-01-01'
        GROUP BY 1
        HAVING COUNT(*) > 1
    )
ORDER BY
    c.customer_unique_id,
    fp.first_purchase_month,
    purchase_month;
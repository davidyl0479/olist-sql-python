/*
 * Revenue by Intermediate Geographic Region (SP):
 * Calculates the total revenue for each Intermediate Geographic Region in SP.
 * Uses sp_region_mapping table to map cities to regions.
 * OPTIMIZED: Aggregates by city first to avoid expensive join on 100k+ rows.
 */
WITH city_revenue AS (
    SELECT
        c.customer_city,
        SUM(p.payment_value) AS city_total
    FROM
        order_payments p
    INNER JOIN
        orders o ON p.order_id = o.order_id
    INNER JOIN
        customers c ON o.customer_id = c.customer_id
    WHERE
        o.order_status = 'delivered'
        AND c.customer_state = 'SP'
    GROUP BY
        c.customer_city
)
SELECT
    m.intermediate_region,
    SUM(cr.city_total) AS total_revenue
FROM
    city_revenue cr
INNER JOIN
    sp_region_mapping m 
    ON TRIM(LOWER(cr.customer_city)) = TRIM(LOWER(m.city_name)) 
    OR TRIM(LOWER(cr.customer_city)) = TRIM(m.city_name_normalized)
GROUP BY
    m.intermediate_region
ORDER BY
    total_revenue DESC;

/*
 * Aggregate and Compare:
 * Calculates the total order value (price + freight) from items
 * and compares it with the total payment value from payments.
 */
WITH items_agg AS (
    SELECT 
        order_id, 
        ROUND(SUM(price + freight_value), 2) as total_item_value
    FROM order_items
    GROUP BY order_id
),
payments_agg AS (
    SELECT 
        order_id, 
        ROUND(SUM(payment_value), 2) as total_payment_value,
        MAX(payment_installments) as max_installments,
        STRING_AGG(DISTINCT payment_type, ', ') as payment_types
    FROM order_payments
    GROUP BY order_id
)
SELECT 
    i.order_id,
    i.total_item_value,
    p.total_payment_value,
    (i.total_item_value - p.total_payment_value) as difference,
    p.max_installments,
    p.payment_types
FROM items_agg i
JOIN payments_agg p ON i.order_id = p.order_id
ORDER BY ABS(i.total_item_value - p.total_payment_value);

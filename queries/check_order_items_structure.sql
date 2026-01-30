/*
 * Check Order Items Structure:
 * Finds an order with multiple items to demonstrate how order_id is repeated
 * with incrementing order_item_id.
 */
SELECT 
    order_id,
    order_item_id,
    product_id,
    price,
    freight_value
FROM order_items
WHERE order_id IN (
    -- Subquery to find one order with multiple items
    SELECT order_id
    FROM order_items
    GROUP BY order_id
    HAVING COUNT(*) > 1
    LIMIT 1
)
ORDER BY order_item_id;

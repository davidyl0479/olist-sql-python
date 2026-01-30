/*
 * Count Customers by State:
 * Counts the number of unique customers (customer_unique_id) for each state.
 */
SELECT 
    customer_state,
    COUNT(DISTINCT customer_unique_id) as customer_count
FROM customers
GROUP BY customer_state
ORDER BY customer_count DESC;

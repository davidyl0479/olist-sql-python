SELECT 
    (SELECT count(*) FROM orders) as orders_count,
    (SELECT count(*) FROM products) as products_count,
    (SELECT count(*) FROM sellers) as sellers_count,
    (SELECT count(*) FROM customers) as customers_count;
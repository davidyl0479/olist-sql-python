-- Import data from CSV to orders_dataset table
COPY orders(order_id, customer_id, order_status, order_purchase_timestamp, order_approved_at, order_delivered_carrier_date, order_delivered_customer_date, order_estimated_delivery_date)
FROM 'C:/Users/david/Projects/SaaS_SQL_OlistEcom/data/olist_orders_dataset.csv'
DELIMITER ','
CSV HEADER;
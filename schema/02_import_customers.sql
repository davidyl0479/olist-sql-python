-- Import data from CSV to customers table (PostgreSQL syntax)
COPY customers(customer_id, customer_unique_id, customer_zip_code_prefix, customer_city, customer_state)
FROM 'C:/Users/david/Projects/SaaS_SQL_OlistEcom/data/olist_customers_dataset.csv'
DELIMITER ','
CSV HEADER;
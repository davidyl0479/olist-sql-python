-- 1. Order Items
CREATE TABLE order_items (
    order_id VARCHAR(32),
    order_item_id INTEGER,
    product_id VARCHAR(32),
    seller_id VARCHAR(32),
    shipping_limit_date TIMESTAMP,
    price NUMERIC,
    freight_value NUMERIC
);

COPY order_items(order_id, order_item_id, product_id, seller_id, shipping_limit_date, price, freight_value)
FROM 'C:/Users/david/Projects/SaaS_SQL_OlistEcom/data/olist_order_items_dataset.csv'
DELIMITER ','
CSV HEADER;

-- 2. Order Payments
CREATE TABLE order_payments (
    order_id VARCHAR(32),
    payment_sequential INTEGER,
    payment_type VARCHAR(50),
    payment_installments INTEGER,
    payment_value NUMERIC
);

COPY order_payments(order_id, payment_sequential, payment_type, payment_installments, payment_value)
FROM 'C:/Users/david/Projects/SaaS_SQL_OlistEcom/data/olist_order_payments_dataset.csv'
DELIMITER ','
CSV HEADER;

-- 3. Order Reviews
CREATE TABLE order_reviews (
    review_id VARCHAR(32),
    order_id VARCHAR(32),
    review_score INTEGER,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date TIMESTAMP,
    review_answer_timestamp TIMESTAMP
);

COPY order_reviews(review_id, order_id, review_score, review_comment_title, review_comment_message, review_creation_date, review_answer_timestamp)
FROM 'C:/Users/david/Projects/SaaS_SQL_OlistEcom/data/olist_order_reviews_dataset.csv'
DELIMITER ','
CSV HEADER;

-- 4. Products
CREATE TABLE products (
    product_id VARCHAR(32) PRIMARY KEY,
    product_category_name VARCHAR(255),
    product_name_lenght INTEGER,
    product_description_lenght INTEGER,
    product_photos_qty INTEGER,
    product_weight_g INTEGER,
    product_length_cm INTEGER,
    product_height_cm INTEGER,
    product_width_cm INTEGER
);

COPY products(product_id, product_category_name, product_name_lenght, product_description_lenght, product_photos_qty, product_weight_g, product_length_cm, product_height_cm, product_width_cm)
FROM 'C:/Users/david/Projects/SaaS_SQL_OlistEcom/data/olist_products_dataset.csv'
DELIMITER ','
CSV HEADER;

-- 5. Sellers
CREATE TABLE sellers (
    seller_id VARCHAR(32) PRIMARY KEY,
    seller_zip_code_prefix VARCHAR(5),
    seller_city VARCHAR(255),
    seller_state VARCHAR(2)
);

COPY sellers(seller_id, seller_zip_code_prefix, seller_city, seller_state)
FROM 'C:/Users/david/Projects/SaaS_SQL_OlistEcom/data/olist_sellers_dataset.csv'
DELIMITER ','
CSV HEADER;

-- 6. Geolocation
CREATE TABLE geolocation (
    geolocation_zip_code_prefix VARCHAR(5),
    geolocation_lat NUMERIC,
    geolocation_lng NUMERIC,
    geolocation_city VARCHAR(255),
    geolocation_state VARCHAR(2)
);

COPY geolocation(geolocation_zip_code_prefix, geolocation_lat, geolocation_lng, geolocation_city, geolocation_state)
FROM 'C:/Users/david/Projects/SaaS_SQL_OlistEcom/data/olist_geolocation_dataset.csv'
DELIMITER ','
CSV HEADER;

-- 7. Product Category Translation
CREATE TABLE product_category_translation (
    product_category_name VARCHAR(255),
    product_category_name_english VARCHAR(255)
);

COPY product_category_translation(product_category_name, product_category_name_english)
FROM 'C:/Users/david/Projects/SaaS_SQL_OlistEcom/data/product_category_name_translation.csv'
DELIMITER ','
CSV HEADER;

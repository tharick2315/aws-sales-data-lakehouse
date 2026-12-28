-- Replace BUCKET_NAME. Run one statement at a time.
CREATE DATABASE IF NOT EXISTS sales;

CREATE EXTERNAL TABLE IF NOT EXISTS sales.daily_sales (
  order_date date, total_orders bigint, total_quantity bigint, total_revenue decimal(18,2)
) STORED AS PARQUET LOCATION 's3://BUCKET_NAME/gold/daily_sales/';

CREATE EXTERNAL TABLE IF NOT EXISTS sales.product_sales (
  product string, category string, total_orders bigint, total_quantity bigint,
  total_revenue decimal(18,2)
) STORED AS PARQUET LOCATION 's3://BUCKET_NAME/gold/product_sales/';

SELECT * FROM sales.daily_sales ORDER BY order_date;

SELECT category, SUM(total_revenue) AS revenue
FROM sales.product_sales GROUP BY category ORDER BY revenue DESC;

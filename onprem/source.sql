CREATE DATABASE IF NOT EXISTS shop_db;
CREATE TABLE IF NOT EXISTS shop_db.orders (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  customer VARCHAR(100) NOT NULL,
  product VARCHAR(100) NOT NULL,
  quantity INT NOT NULL,
  price DECIMAL(10,2) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO shop_db.orders (customer, product, quantity, price) VALUES
  ('Arun','Laptop',1,55000), ('Priya','Mouse',2,450), ('Kumar','Keyboard',1,1200);

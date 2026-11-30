CREATE DATABASE IF NOT EXISTS retail_db;
USE retail_db;

DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS discounts;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS stores;

CREATE TABLE stores (
  store_id INT PRIMARY KEY AUTO_INCREMENT,
  store_name VARCHAR(60) NOT NULL,
  city VARCHAR(60) NOT NULL
);

CREATE TABLE products (
  product_id INT PRIMARY KEY AUTO_INCREMENT,
  brand ENUM('Nike','Adidas','Puma','Levi') NOT NULL,
  category VARCHAR(40) NOT NULL,       -- T-Shirt, Jeans, Shoes, Jacket
  color VARCHAR(30) NOT NULL,
  size ENUM('XS','S','M','L','XL') NOT NULL,
  price INT NOT NULL,
  stock_quantity INT NOT NULL,
  CHECK (price BETWEEN 10 AND 500)
);

CREATE TABLE discounts (
  discount_id INT PRIMARY KEY AUTO_INCREMENT,
  product_id INT NOT NULL,
  pct_discount DECIMAL(5,2) NOT NULL,
  FOREIGN KEY (product_id) REFERENCES products(product_id),
  CHECK (pct_discount BETWEEN 0 AND 100)
);

CREATE TABLE sales (
  sale_id INT PRIMARY KEY AUTO_INCREMENT,
  product_id INT NOT NULL,
  store_id INT NOT NULL,
  quantity INT NOT NULL,
  sale_date DATE NOT NULL,
  FOREIGN KEY (product_id) REFERENCES products(product_id),
  FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

-- Read-only user for the app (run as admin, change the password)
CREATE USER IF NOT EXISTS 'retail_ro'@'%' IDENTIFIED BY 'change_me';
GRANT SELECT ON retail_db.* TO 'retail_ro'@'%';
FLUSH PRIVILEGES;

CREATE DATABASE IF NOT EXISTS farsight_db;
USE farsight_db;

CREATE TABLE IF NOT EXISTS sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    quantity_sold INT NOT NULL CHECK (quantity_sold > 0),
    unit_price DECIMAL(10, 2) NOT NULL CHECK (unit_price > 0),
    sale_date DATE NOT NULL
);

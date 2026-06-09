-- Retail Sales Performance Analysis
-- SQL queries for Data Analyst portfolio project

-- 1. Preview the dataset
SELECT *
FROM retail_sales
LIMIT 10;

-- 2. Create revenue field for analysis
SELECT
    order_id,
    order_date,
    region,
    customer_segment,
    product_category,
    product_name,
    quantity,
    unit_price,
    quantity * unit_price AS revenue,
    payment_method
FROM retail_sales;

-- 3. Overall KPIs
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(quantity * unit_price), 2) AS total_revenue,
    ROUND(AVG(quantity * unit_price), 2) AS average_order_value
FROM retail_sales;

-- 4. Revenue by product category
SELECT
    product_category,
    ROUND(SUM(quantity * unit_price), 2) AS total_revenue,
    SUM(quantity) AS units_sold,
    COUNT(DISTINCT order_id) AS orders
FROM retail_sales
GROUP BY product_category
ORDER BY total_revenue DESC;

-- 5. Monthly revenue trend
SELECT
    strftime('%Y-%m', order_date) AS order_month,
    ROUND(SUM(quantity * unit_price), 2) AS monthly_revenue,
    COUNT(DISTINCT order_id) AS orders
FROM retail_sales
GROUP BY order_month
ORDER BY order_month;

-- 6. Revenue by customer segment
SELECT
    customer_segment,
    ROUND(SUM(quantity * unit_price), 2) AS total_revenue,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(AVG(quantity * unit_price), 2) AS average_order_value
FROM retail_sales
GROUP BY customer_segment
ORDER BY total_revenue DESC;

-- 7. Revenue by region
SELECT
    region,
    ROUND(SUM(quantity * unit_price), 2) AS total_revenue,
    SUM(quantity) AS units_sold
FROM retail_sales
GROUP BY region
ORDER BY total_revenue DESC;

-- 8. Payment method performance
SELECT
    payment_method,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(quantity * unit_price), 2) AS total_revenue
FROM retail_sales
GROUP BY payment_method
ORDER BY total_revenue DESC;

-- 9. Top 10 products by revenue
SELECT
    product_name,
    product_category,
    ROUND(SUM(quantity * unit_price), 2) AS total_revenue,
    SUM(quantity) AS units_sold
FROM retail_sales
GROUP BY product_name, product_category
ORDER BY total_revenue DESC
LIMIT 10;

--What products are being returned, where are returns happening, and what is their business impact?

--Total Returned Quantity
SELECT
    SUM(Returned_Quantity) AS Total_Returned_Units
FROM Returns_View;

--Top 10 Most Returned Products
SELECT TOP 10
    product_name,
    SUM(Returned_Quantity) AS Total_Returns
FROM Returns_View
GROUP BY product_name
ORDER BY Total_Returns DESC;

--Top Brands by Returned Quantity
SELECT
    product_brand,
    SUM(Returned_Quantity) AS Total_Returns
FROM Returns_View
GROUP BY product_brand
ORDER BY Total_Returns DESC;

--Return Value by Product
SELECT
    product_name,
    SUM(Return_Value) AS Total_Return_Value
FROM Returns_View
GROUP BY product_name
ORDER BY Total_Return_Value DESC;

--Return Cost by Product
SELECT
    product_name,
    SUM(Return_Cost) AS Total_Return_Cost
FROM Returns_View
GROUP BY product_name
ORDER BY Total_Return_Cost DESC;

--Return Value by Brand
SELECT
    product_brand,
    SUM(Return_Value) AS Total_Return_Value
FROM Returns_View
GROUP BY product_brand
ORDER BY Total_Return_Value DESC;

--Average Return Quantity per Product
SELECT
    product_name,
    ROUND(AVG(Returned_Quantity),2) AS Avg_Return_Qty
FROM Returns_View
GROUP BY product_name
ORDER BY Avg_Return_Qty DESC;

--Return Quantity by Month
SELECT
    YEAR(return_date) AS Return_Year,
    MONTH(return_date) AS Return_Month,
    SUM(Returned_Quantity) AS Total_Returns
FROM Returns_View
GROUP BY
    YEAR(return_date),
    MONTH(return_date)
ORDER BY
    Return_Year,
    Return_Month;

--Products with No Returns
SELECT
    p.product_name
FROM Products p
LEFT JOIN Returns r
ON p.product_id = r.product_id
WHERE r.product_id IS NULL;

--Overall Return Rate
SELECT
    r.Returned_Units,
    s.Sold_Units,
    ROUND(r.Returned_Units * 100.0 / s.Sold_Units, 2) AS Return_Rate_Percentage
FROM (SELECT SUM(Returned_Quantity) AS Returned_Units FROM Returns_View) r
CROSS JOIN (SELECT SUM(quantity) AS Sold_Units FROM Sales_View) s;

--Return Rate by Product
--Sales and returns are each totalled per product BEFORE the join.
--Joining the raw rows repeats every return once per sale and inflates the rate.
WITH ProductSales AS
(
    SELECT
        product_id,
        product_name,
        SUM(quantity) AS Sold_Qty
    FROM Sales_View
    GROUP BY
        product_id,
        product_name
),
ProductReturns AS
(
    SELECT
        product_id,
        SUM(quantity) AS Returned_Qty
    FROM Returns
    GROUP BY product_id
)
SELECT
    ps.product_name,
    COALESCE(pr.Returned_Qty, 0) AS Returned_Qty,
    ps.Sold_Qty,
    ROUND(COALESCE(pr.Returned_Qty, 0) * 100.0 / ps.Sold_Qty, 2) AS Return_Percentage
FROM ProductSales ps
LEFT JOIN ProductReturns pr
ON ps.product_id = pr.product_id
ORDER BY Return_Percentage DESC;

--Return Rate by Store
WITH StoreSales AS
(
    SELECT store_id, SUM(quantity) AS Sold_Qty
    FROM Transactions
    GROUP BY store_id
),
StoreReturns AS
(
    SELECT store_id, SUM(quantity) AS Returned_Qty
    FROM Returns
    GROUP BY store_id
)
SELECT
    st.store_name,
    COALESCE(sr.Returned_Qty, 0) AS Returned_Qty,
    ss.Sold_Qty,
    ROUND(COALESCE(sr.Returned_Qty, 0) * 100.0 / ss.Sold_Qty, 2) AS Return_Percentage
FROM StoreSales ss
JOIN Stores st
ON ss.store_id = st.store_id
LEFT JOIN StoreReturns sr
ON ss.store_id = sr.store_id
ORDER BY Return_Percentage DESC;

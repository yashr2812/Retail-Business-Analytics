--Who are our customers, and how do different customer segments contribute to the business?

--Top 10 Customers by Revenue
SELECT TOP 10
    customer_id,
    first_name,
    last_name,
    SUM(Sales) AS Total_Revenue
FROM Customer_Sales_View
GROUP BY
    customer_id,
    first_name,
    last_name
ORDER BY Total_Revenue DESC;

--Top 10 Customers by Profit
SELECT TOP 10
    customer_id,
    first_name,
    last_name,
    SUM(Profit) AS Total_Profit
FROM Customer_Sales_View
GROUP BY
    customer_id,
    first_name,
    last_name
ORDER BY Total_Profit DESC;

--Revenue by Gender
SELECT
    gender,
    SUM(Sales) AS Revenue
FROM Customer_Sales_View
GROUP BY gender
ORDER BY Revenue DESC;

--Profit by Gender
SELECT
    gender,
    SUM(Profit) AS Profit
FROM Customer_Sales_View
GROUP BY gender
ORDER BY Profit DESC;

--Revenue by Marital Status
SELECT
    marital_status,
    SUM(Sales) AS Revenue
FROM Customer_Sales_View
GROUP BY marital_status
ORDER BY Revenue DESC;

--Revenue by Education Level
SELECT
    education,
    SUM(Sales) AS Revenue
FROM Customer_Sales_View
GROUP BY education
ORDER BY Revenue DESC;

--Revenue by Occupation
SELECT
    occupation,
    SUM(Sales) AS Revenue
FROM Customer_Sales_View
GROUP BY occupation
ORDER BY Revenue DESC;

--Revenue by Member Card Type
SELECT
    member_card,
    SUM(Sales) AS Revenue
FROM Customer_Sales_View
GROUP BY member_card
ORDER BY Revenue DESC;

--. Revenue by Income Group
SELECT
    yearly_income,
    SUM(Sales) AS Revenue
FROM Customer_Sales_View
GROUP BY yearly_income
ORDER BY Revenue DESC;

--Revenue by Customer Country
SELECT
    customer_country,
    SUM(Sales) AS Revenue
FROM Customer_Sales_View
GROUP BY customer_country
ORDER BY Revenue DESC;

--Revenue by Customer State
SELECT
    customer_state_province,
    SUM(Sales) AS Revenue
FROM Customer_Sales_View
GROUP BY customer_state_province
ORDER BY Revenue DESC;

--Revenue by Customer City
SELECT
    customer_city,
    SUM(Sales) AS Revenue
FROM Customer_Sales_View
GROUP BY customer_city
ORDER BY Revenue DESC;

--Customer Segments by Spend
--Ranked against each other instead of fixed $2,500 / $5,000 cut-offs, which
--put every customer in Bronze because the top customer spent $2,235.
--Gold = top 20% of buyers, Silver = next 30%, Bronze = remaining 50%.
--These are spend segments, not the member_card loyalty tiers.
WITH CustomerRevenue AS
(
    SELECT
        customer_id,
        SUM(Sales) AS Revenue
    FROM Sales_View
    GROUP BY customer_id
),
CustomerOrders AS
(
    SELECT
        customer_id,
        COUNT(*) AS Orders
    FROM Orders_View
    GROUP BY customer_id
),
Ranked AS
(
    SELECT
        r.customer_id,
        r.Revenue,
        o.Orders,
        NTILE(10) OVER (ORDER BY r.Revenue DESC, r.customer_id) AS Spend_Decile
    FROM CustomerRevenue r
    JOIN CustomerOrders o
    ON r.customer_id = o.customer_id
),
Segmented AS
(
    SELECT
        *,
        CASE
            WHEN Spend_Decile <= 2 THEN 'Gold'
            WHEN Spend_Decile <= 5 THEN 'Silver'
            ELSE 'Bronze'
        END AS Segment
    FROM Ranked
)
SELECT
    Segment,
    COUNT(*) AS Customers,
    SUM(Revenue) AS Revenue,
    ROUND(SUM(Revenue) * 100.0 / SUM(SUM(Revenue)) OVER (), 1) AS Revenue_Percentage,
    ROUND(AVG(Revenue), 2) AS Avg_Revenue_Per_Customer,
    ROUND(AVG(Orders * 1.0), 1) AS Avg_Orders_Per_Customer
FROM Segmented
GROUP BY Segment
ORDER BY Avg_Revenue_Per_Customer DESC;

--Repeat Purchase Rate (customers with 2 or more orders)
SELECT
    COUNT(*) AS Buyers,
    SUM(CASE WHEN Orders >= 2 THEN 1 ELSE 0 END) AS Repeat_Buyers,
    ROUND(SUM(CASE WHEN Orders >= 2 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS Repeat_Rate_Percentage
FROM
(
    SELECT customer_id, COUNT(*) AS Orders
    FROM Orders_View
    GROUP BY customer_id
) AS CustomerOrders;

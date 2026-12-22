--Which stores and regions are driving business performance, and which ones need attention?

--Top 10 Stores by Revenue
SELECT TOP 10
    store_name,
    SUM(Sales) AS Total_Revenue
FROM Store_Sales_View
GROUP BY store_name
ORDER BY Total_Revenue DESC;

--Bottom 10 Stores by Revenue
SELECT TOP 10
    store_name,
    SUM(Sales) AS Total_Revenue
FROM Store_Sales_View
GROUP BY store_name
ORDER BY Total_Revenue ASC;

--Top Stores by Profit
SELECT
    store_name,
    SUM(Profit) AS Total_Profit
FROM Store_Sales_View
GROUP BY store_name
ORDER BY Total_Profit DESC;

--Revenue by Store Type
SELECT
    store_type,
    SUM(Sales) AS Total_Revenue
FROM Store_Sales_View
GROUP BY store_type
ORDER BY Total_Revenue DESC;

--Profit by Store Type
SELECT
    store_type,
    SUM(Profit) AS Total_Profit
FROM Store_Sales_View
GROUP BY store_type
ORDER BY Total_Profit DESC;

--Revenue by Region
SELECT
    sales_region,
    SUM(Sales) AS Total_Revenue
FROM Store_Sales_View
GROUP BY sales_region
ORDER BY Total_Revenue DESC;

--Profit by Region
SELECT
    sales_region,
    SUM(Profit) AS Total_Profit
FROM Store_Sales_View
GROUP BY sales_region
ORDER BY Total_Profit DESC;

--Revenue by Sales District
SELECT
    sales_district,
    SUM(Sales) AS Total_Revenue
FROM Store_Sales_View
GROUP BY sales_district
ORDER BY Total_Revenue DESC;

--Revenue by Store Country
SELECT
    store_country,
    SUM(Sales) AS Total_Revenue
FROM Store_Sales_View
GROUP BY store_country
ORDER BY Total_Revenue DESC;

--Revenue by Store City
SELECT
    store_city,
    SUM(Sales) AS Total_Revenue
FROM Store_Sales_View
GROUP BY store_city
ORDER BY Total_Revenue DESC;

--Average Line Item Value by Store
SELECT
    store_name,
    ROUND(AVG(Sales),2) AS Average_Line_Item_Revenue
FROM Store_Sales_View
GROUP BY store_name
ORDER BY Average_Line_Item_Revenue DESC;

--Average Line Item Profit by Store
SELECT
    store_name,
    ROUND(AVG(Profit),2) AS Average_Line_Item_Profit
FROM Store_Sales_View
GROUP BY store_name
ORDER BY Average_Line_Item_Profit DESC;

--Store Ranking on a Like-for-Like Year (1998)
--11 of the 24 stores have no 1997 sales, so two-year totals favour the
--13 stores that traded in both years. 1998 is the only year all 24 traded.
WITH StoreYear AS
(
    SELECT
        store_id,
        store_name,
        store_type,
        SUM(CASE WHEN YEAR(transaction_date) = 1997 THEN Sales END) AS Revenue_1997,
        SUM(CASE WHEN YEAR(transaction_date) = 1998 THEN Sales END) AS Revenue_1998,
        SUM(Sales) AS Two_Year_Revenue
    FROM Store_Sales_View
    GROUP BY
        store_id,
        store_name,
        store_type
)
SELECT
    store_name,
    store_type,
    Revenue_1997,
    Revenue_1998,
    RANK() OVER (ORDER BY Revenue_1998 DESC) AS Rank_1998,
    RANK() OVER (ORDER BY Two_Year_Revenue DESC) AS Rank_Two_Year,
    ROUND((Revenue_1998 - Revenue_1997) * 100.0 / Revenue_1997, 1) AS Growth_Percentage
FROM StoreYear
ORDER BY Rank_1998;

--Where the 1998 Growth Came From: Existing vs New Stores
WITH StoreYear AS
(
    SELECT
        store_id,
        SUM(CASE WHEN YEAR(transaction_date) = 1997 THEN Sales ELSE 0 END) AS Revenue_1997,
        SUM(CASE WHEN YEAR(transaction_date) = 1998 THEN Sales ELSE 0 END) AS Revenue_1998
    FROM Sales_View
    GROUP BY store_id
)
SELECT
    CASE WHEN Revenue_1997 > 0 THEN 'Existing stores' ELSE 'New stores in 1998' END AS Store_Group,
    COUNT(*) AS Stores,
    SUM(Revenue_1997) AS Revenue_1997,
    SUM(Revenue_1998) AS Revenue_1998,
    ROUND((SUM(Revenue_1998) - SUM(Revenue_1997)) * 100.0 / NULLIF(SUM(Revenue_1997), 0), 1) AS Growth_Percentage,
    ROUND(
        (SUM(Revenue_1998) - SUM(Revenue_1997)) * 100.0 /
        SUM(SUM(Revenue_1998) - SUM(Revenue_1997)) OVER (),
        1
    ) AS Share_Of_Growth_Percentage
FROM StoreYear
GROUP BY CASE WHEN Revenue_1997 > 0 THEN 'Existing stores' ELSE 'New stores in 1998' END;

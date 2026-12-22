USE MavenMarket;
GO

/* Clear every table before loading, so the script is safe to run again.
   Returns and the two Transactions tables have no primary key, so a second
   run used to load them twice and double revenue, units and returns. */
DELETE FROM dbo.Returns;
DELETE FROM dbo.Transactions_1997;
DELETE FROM dbo.Transactions_1998;
DELETE FROM dbo.Stores;
DELETE FROM dbo.Regions;
DELETE FROM dbo.Products;
DELETE FROM dbo.Customers;
DELETE FROM dbo.Calendar;
GO


BULK INSERT dbo.Calendar
FROM 'C:\Users\rauty\Downloads\MavenMarket_Calendar.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0A',
    TABLOCK
);
GO

BULK INSERT dbo.Customers
FROM 'C:\Users\rauty\Downloads\MavenMarket_Customers.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0A',
    TABLOCK
);
GO


BULK INSERT dbo.Products
FROM 'C:\Users\rauty\Downloads\MavenMarket_Products.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0A',
    TABLOCK
);
GO



BULK INSERT dbo.Regions
FROM 'C:\Users\rauty\Downloads\MavenMarket_Regions.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0A',
    TABLOCK
);
GO



BULK INSERT dbo.Stores
FROM 'C:\Users\rauty\Downloads\MavenMarket_Stores.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0A',
    TABLOCK
);
GO


BULK INSERT dbo.Returns
FROM 'C:\Users\rauty\Downloads\MavenMarket_Returns_1997-1998.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0A',
    TABLOCK
);
GO


BULK INSERT dbo.Transactions_1997
FROM 'C:\Users\rauty\Downloads\MavenMarket_Transactions_1997.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0A',
    TABLOCK
);
GO


BULK INSERT dbo.Transactions_1998
FROM 'C:\Users\rauty\Downloads\MavenMarket_Transactions_1998.csv'
WITH
(
    FORMAT = 'CSV',
    FIRSTROW = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '0x0A',
    TABLOCK
);
GO


/* The CSV files use Windows line endings, which leave a hidden carriage
   return on the last text column of each file. Remove it. */
UPDATE dbo.Regions SET sales_region = REPLACE(sales_region, CHAR(13), '');
UPDATE dbo.Customers SET homeowner = REPLACE(homeowner, CHAR(13), '');
UPDATE dbo.Products SET low_fat = REPLACE(low_fat, CHAR(13), '');
GO

/* Row-count check: every line should say OK */
SELECT
    Table_Name,
    Loaded_Rows,
    Expected_Rows,
    CASE WHEN Loaded_Rows = Expected_Rows THEN 'OK' ELSE 'CHECK' END AS Status
FROM
(
    SELECT 'Transactions_1997' AS Table_Name, COUNT(*) AS Loaded_Rows, 86837 AS Expected_Rows FROM dbo.Transactions_1997
    UNION ALL
    SELECT 'Transactions_1998', COUNT(*), 182883 FROM dbo.Transactions_1998
    UNION ALL
    SELECT 'Returns', COUNT(*), 7087 FROM dbo.Returns
    UNION ALL
    SELECT 'Products', COUNT(*), 1560 FROM dbo.Products
    UNION ALL
    SELECT 'Customers', COUNT(*), 10281 FROM dbo.Customers
    UNION ALL
    SELECT 'Stores', COUNT(*), 24 FROM dbo.Stores
) AS RowCounts;
GO

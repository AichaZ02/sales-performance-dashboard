USE [AdventureWorksDW2025]
GO

/****** Object:  View [dbo].[vw_MonthlyRevenue]    Script Date: 26/03/2026 20:23:15 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

USE [AdventureWorksDW2025]
GO

/****** Object:  View [dbo].[vw_ProductPerformance]    Script Date: 26/03/2026 20:29:44 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO


CREATE VIEW [dbo].[vw_ProductPerformance] AS
SELECT 
    pc.EnglishProductCategoryName AS Category,
    ps.EnglishProductSubcategoryName AS Subcategory,
    SUM(f.SalesAmount) AS TotalRevenue,
    SUM(f.OrderQuantity) AS TotalUnitsSold,
    AVG(f.UnitPrice) AS AvgUnitPrice
FROM FactInternetSales f
JOIN DimProduct p ON f.ProductKey = p.ProductKey
JOIN DimProductSubcategory ps ON p.ProductSubcategoryKey = ps.ProductSubcategoryKey
JOIN DimProductCategory pc ON ps.ProductCategoryKey = pc.ProductCategoryKey
GROUP BY pc.EnglishProductCategoryName, ps.EnglishProductSubcategoryName
GO

USE [AdventureWorksDW2025]
GO

/****** Object:  View [dbo].[vw_CustomerSegments]    Script Date: 26/03/2026 20:30:20 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO


CREATE VIEW [dbo].[vw_CustomerSegments] AS
SELECT 
    c.Gender,
    c.EnglishEducation,
    c.EnglishOccupation,
    COUNT(DISTINCT f.CustomerKey) AS TotalCustomers,
    SUM(f.SalesAmount) AS TotalRevenue,
    AVG(f.SalesAmount) AS AvgOrderValue
FROM FactInternetSales f
JOIN DimCustomer c ON f.CustomerKey = c.CustomerKey
GROUP BY c.Gender, c.EnglishEducation, c.EnglishOccupation

GO

CREATE VIEW [dbo].[vw_MonthlyRevenue] AS
SELECT 
    d.CalendarYear,
    d.MonthNumberOfYear,
    d.EnglishMonthName,
    SUM(f.SalesAmount) AS TotalRevenue,
    COUNT(*) AS TotalOrders
FROM FactInternetSales f
JOIN DimDate d ON f.OrderDateKey = d.DateKey
GROUP BY d.CalendarYear, d.MonthNumberOfYear, d.EnglishMonthName

GO




USE AdventureWorksDW2025

GO

CREATE VIEW vw_RevenueByCountry AS
SELECT 
    t.SalesTerritoryCountry,
    t.SalesTerritoryRegion,
    SUM(f.SalesAmount) AS TotalRevenue,
    COUNT(*) AS TotalOrders
FROM FactInternetSales f
JOIN DimSalesTerritory t ON f.SalesTerritoryKey = t.SalesTerritoryKey
GROUP BY t.SalesTerritoryCountry, t.SalesTerritoryRegion
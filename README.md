# Sales Performance Dashboard

An end-to-end Business Intelligence project simulating a real-world retail analytics solution, built with SQL Server, Python, and Power BI.

---

## Project Overview

This project demonstrates a full BI pipeline:

- **Data Source:** AdventureWorksDW2025 (Microsoft sample database)
- **ETL:** Python script to extract, clean, transform and load data
- **Data Warehouse:** SQL Server with analytical views
- **Visualization:** Power BI dashboard with 3 pages and DAX measures

---

## Architecture

```
SQL Server (AdventureWorksDW2025)
        ↓
Python ETL Pipeline (extract → transform → load)
        ↓
Analytical Views (SQL Server)
        ↓
Power BI Dashboard (3 pages)
```

---

## Dashboard Pages

### 1. Overview

- Total Revenue, Total Orders, Average Order Value, YoY Growth %
- Revenue trend over time (line chart)
- Revenue by country (bar chart)
- Year slicer for dynamic filtering

### 2. Product Analysis

- Revenue by product category
- Units sold by subcategory
- Average price by subcategory

### 3. Customer Analysis

- Revenue by occupation
- Revenue by education level
- Revenue split by gender

---

## ETL Pipeline

The Python ETL script (`etl/etl_pipeline.py`) performs the following steps:

**Extract**

- Pulls raw data from 4 SQL Server tables: FactInternetSales, DimCustomer, DimProduct, DimDate

**Transform**

- Selects and renames relevant columns
- Decodes gender values (M/F → Male/Female)
- Drops null values to ensure data quality
- Merges all tables into one flat analytical table
- Calculates new business metrics:
  - `Margin` = ListPrice - StandardCost
  - `TotalCost` = StandardCost × OrderQuantity
  - `GrossProfit` = SalesAmount - TotalCost
  - `ProfitMargin%` = (GrossProfit / SalesAmount) × 100

**Load**

- Creates a new table `FactSalesAnalytics` in SQL Server
- Inserts all transformed rows

---

## SQL Views

Four analytical views created in SQL Server (`sql/views.sql`):

| View                    | Description                                           |
| ----------------------- | ----------------------------------------------------- |
| `vw_MonthlyRevenue`     | Monthly revenue and order count by year               |
| `vw_CustomerSegments`   | Revenue segmented by gender, education and occupation |
| `vw_ProductPerformance` | Revenue, units sold and avg price by product category |
| `vw_RevenueByCountry`   | Revenue and orders by sales territory and country     |

---

## DAX Measures

| Measure         | Formula                                               |
| --------------- | ----------------------------------------------------- |
| Total Revenue   | `SUM(vw_MonthlyRevenue[TotalRevenue])`                |
| Total Orders    | `SUM(vw_MonthlyRevenue[TotalOrders])`                 |
| Avg Order Value | `DIVIDE([Total Revenue], [Total Orders])`             |
| YoY Growth %    | Year-over-year revenue growth using CALCULATE and MAX |

---

## Tech Stack

| Tool             | Purpose                       |
| ---------------- | ----------------------------- |
| SQL Server 2022  | Database and analytical views |
| Python 3.x       | ETL pipeline                  |
| pandas           | Data transformation           |
| pyodbc           | SQL Server connection         |
| Power BI Desktop | Dashboard and visualization   |
| DAX              | Business measures and KPIs    |
| SSMS             | Database management           |

---

## Screenshots

### Overview

![Overview](screenshots/overview.png)

### Product Analysis

![Product Analysis](screenshots/product_analysis.png)

### Customer Analysis

![Customer Analysis](screenshots/customer_analysis.png)

---

## How to Run

1. Restore `AdventureWorksDW2025.bak` into SQL Server
2. Run `sql/views.sql` to create the analytical views
3. Run `etl/etl_pipeline.py` to build the `FactSalesAnalytics` table
4. Open the `.pbix` file in Power BI Desktop and refresh the data

---

## Author

Aicha Zouhair - [LinkedIn Profile](https://www.linkedin.com/in/aicha-zouhair-495a991b7)

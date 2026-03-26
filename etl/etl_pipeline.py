import pandas as pd
import pyodbc
from datetime import datetime

SERVER = 'localhost'
DATABASE = 'AdventureWorksDW2025'


def get_connection():
    conn = pyodbc.connect(
        f'DRIVER={{ODBC Driver 17 for SQL Server}};'
        f'SERVER={SERVER};'
        f'DATABASE={DATABASE};'
        f'Trusted_Connection=yes;'
        f'TrustServerCertificate=yes;'
    )
    return conn


def extract(conn):
    print(f"[{datetime.now()}] Extracting data from SQL Server...")

    sales = pd.read_sql("SELECT * FROM FactInternetSales", conn)
    customers = pd.read_sql("SELECT * FROM DimCustomer", conn)
    products = pd.read_sql("SELECT * FROM DimProduct", conn)
    dates = pd.read_sql("SELECT * FROM DimDate", conn)

    print(f"  Sales rows extracted: {len(sales)}")
    print(f"  Customers rows extracted: {len(customers)}")
    print(f"  Products rows extracted: {len(products)}")
    print(f"  Dates rows extracted: {len(dates)}")

    return sales, customers, products, dates

# ============================================
# STEP 2 - TRANSFORM
# ============================================


def transform(sales, customers, products, dates):
    print(f"[{datetime.now()}] Transforming data...")

    # --- Clean customers ---
    customers = customers[['CustomerKey', 'Gender', 'EnglishEducation',
                           'EnglishOccupation', 'YearlyIncome', 'TotalChildren']]
    customers['Gender'] = customers['Gender'].map({'M': 'Male', 'F': 'Female'})
    customers.dropna(subset=['Gender'], inplace=True)

    # --- Clean products ---
    products = products[['ProductKey', 'EnglishProductName',
                         'StandardCost', 'ListPrice', 'ProductSubcategoryKey']]
    products.dropna(subset=['ProductSubcategoryKey'], inplace=True)
    products['Margin'] = products['ListPrice'] - products['StandardCost']
    products['Margin'] = products['Margin'].round(2)

    # --- Clean dates ---
    dates = dates[['DateKey', 'CalendarYear',
                   'MonthNumberOfYear', 'EnglishMonthName']]

    # --- Clean sales ---
    sales = sales[['SalesOrderNumber', 'CustomerKey', 'ProductKey',
                   'OrderDateKey', 'SalesAmount', 'OrderQuantity', 'UnitPrice']]
    sales.dropna(inplace=True)

    # --- Merge everything into one clean analytical table ---
    df = sales.merge(customers, on='CustomerKey', how='left')
    df = df.merge(products, on='ProductKey', how='left')
    df = df.merge(dates, left_on='OrderDateKey',
                  right_on='DateKey', how='left')

    # --- Add calculated columns ---
    df['TotalCost'] = df['StandardCost'] * df['OrderQuantity']
    df['GrossProfit'] = df['SalesAmount'] - df['TotalCost']
    df['GrossProfit'] = df['GrossProfit'].round(2)
    df['ProfitMargin%'] = (df['GrossProfit'] /
                           df['SalesAmount'] * 100).round(2)

    print(f"  Rows after transformation: {len(df)}")
    print(f"  Columns: {list(df.columns)}")

    return df

# ============================================
# STEP 3 - LOAD
# ============================================


def load(df, conn):
    print(f"[{datetime.now()}] Loading data into SQL Server...")

    cursor = conn.cursor()

    # Drop table if exists and recreate
    cursor.execute("""
        IF OBJECT_ID('dbo.FactSalesAnalytics', 'U') IS NOT NULL
        DROP TABLE dbo.FactSalesAnalytics
    """)

    cursor.execute("""
        CREATE TABLE dbo.FactSalesAnalytics (
            SalesOrderNumber NVARCHAR(50),
            CustomerKey INT,
            ProductKey INT,
            CalendarYear INT,
            MonthNumberOfYear INT,
            EnglishMonthName NVARCHAR(50),
            Gender NVARCHAR(10),
            EnglishEducation NVARCHAR(50),
            EnglishOccupation NVARCHAR(50),
            YearlyIncome FLOAT,
            EnglishProductName NVARCHAR(100),
            Margin FLOAT,
            SalesAmount FLOAT,
            OrderQuantity INT,
            UnitPrice FLOAT,
            TotalCost FLOAT,
            GrossProfit FLOAT,
            ProfitMargin FLOAT
        )
    """)

    # Insert rows
    inserted = 0
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO dbo.FactSalesAnalytics VALUES (
                ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
            )
        """,
                       row['SalesOrderNumber'], row['CustomerKey'], row['ProductKey'],
                       row['CalendarYear'], row['MonthNumberOfYear'], row['EnglishMonthName'],
                       row['Gender'], row['EnglishEducation'], row['EnglishOccupation'],
                       row['YearlyIncome'], row['EnglishProductName'], row['Margin'],
                       row['SalesAmount'], row['OrderQuantity'], row['UnitPrice'],
                       row['TotalCost'], row['GrossProfit'], row['ProfitMargin%']
                       )
        inserted += 1

    conn.commit()
    print(f"  Rows loaded: {inserted}")
    print(f"[{datetime.now()}] ETL pipeline completed successfully! ✅")

# ============================================
# RUN PIPELINE
# ============================================


if __name__ == "__main__":
    print("=" * 50)
    print("   SALES ETL PIPELINE")
    print("=" * 50)
    conn = get_connection()
    sales, customers, products, dates = extract(conn)
    df = transform(sales, customers, products, dates)
    load(df, conn)
    conn.close()

import pandas as pd
from sqlalchemy import create_engine
import json
from datetime import datetime

print("=== ETL Process Started - University Data ===\n")

# ====================== 1. EXTRACTION ======================
print("1. Extracting data from sources...")

# Extract Sales data from CSV
sales_df = pd.read_csv('sales.csv')
print(f"   → Extracted {len(sales_df)} rows from sales.csv")

# Extract Customer data from JSON
with open('customers.json', 'r') as f:
    customers_data = json.load(f)
customers_df = pd.DataFrame(customers_data)
print(f"   → Extracted {len(customers_df)} rows from customers.json")

# ====================== 2. TRANSFORMATION ======================
print("\n2. Transforming data...")

# Clean Sales Data
sales_df = sales_df.drop_duplicates()
sales_df['Date'] = pd.to_datetime(sales_df['Date'])
sales_df['Sale_Month'] = sales_df['Date'].dt.month_name()

# Clean Customer Data
customers_df['Age'] = customers_df['Age'].fillna(customers_df['Age'].mean().round(0))
customers_df = customers_df.rename(columns={'Name': 'Customer_Name', 'City': 'Customer_City'})

# Merge both datasets
merged_df = pd.merge(sales_df, customers_df, on='Customer_ID', how='inner')

print(f"   → Merged dataset has {len(merged_df)} rows")
print("   → Transformation completed successfully!")

# Show sample
print("\nSample of Transformed Data:")
print(merged_df.head())

# ====================== 3. LOADING ======================
print("\n3. Loading transformed data into MySQL...")

# === IMPORTANT: No Password Version ===
engine = create_engine(
    'mysql+pymysql://root:@localhost/university_warehouse',
    connect_args={'connect_timeout': 10}
)

# Load data into database
merged_df.to_sql('fact_sales_enriched', engine, if_exists='replace', index=False)

print("   → Data successfully loaded into table: fact_sales_enriched")
print(f"   → Total records loaded: {len(merged_df)}")

# ====================== Verification ======================
print("\n=== ETL Process Completed Successfully! ===")
print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# Verify by reading back from database
df_check = pd.read_sql("SELECT * FROM fact_sales_enriched LIMIT 5", engine)
print("\nVerification - First 5 rows from database:")
print(df_check)
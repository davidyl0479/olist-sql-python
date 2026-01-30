import pandas as pd
from sqlalchemy import create_engine
import os
import json
from dotenv import load_dotenv


# 1. Connection Details
load_dotenv()
db_connection_str = os.environ.get("DB_CONNECTION_STRING")
db_connection = create_engine(db_connection_str)

print("Loading data...")

# 2. Load Data (Only necessary tables)
# Orders: for dates and status
query_orders = """
    SELECT order_id, order_status, order_purchase_timestamp 
    FROM orders
"""
orders_df = pd.read_sql(query_orders, db_connection)

# Payments: for Total Revenue and AOV
query_payments = """
    SELECT order_id, payment_value 
    FROM order_payments
"""
payments_df = pd.read_sql(query_payments, db_connection)

# Items: for Freight Value
query_items = """
    SELECT order_id, freight_value 
    FROM order_items
"""
items_df = pd.read_sql(query_items, db_connection)

print("Processing data...")

# 3. Preprocessing
# Filter for delivered orders to ensure valid business metrics
orders_delivered = orders_df[orders_df["order_status"] == "delivered"].copy()

# Convert timestamp to datetime
orders_delivered["order_purchase_timestamp"] = pd.to_datetime(
    orders_delivered["order_purchase_timestamp"]
)

# Filter data from January 2017 onwards
orders_delivered = orders_delivered[
    orders_delivered["order_purchase_timestamp"] >= "2017-01-01"
]

# Aggregate Payments per Order (Total value of the order)
order_payments_agg = (
    payments_df.groupby("order_id")["payment_value"].sum().reset_index()
)

# Aggregate Freight per Order
order_items_agg = items_df.groupby("order_id")["freight_value"].sum().reset_index()

# Merge Data
# Left join to keep all delivered orders, even if payment/items are missing (unlikely but safe)
df = orders_delivered.merge(order_payments_agg, on="order_id", how="left")
df = df.merge(order_items_agg, on="order_id", how="left")

# Fill NaNs with 0
df["payment_value"] = df["payment_value"].fillna(0)
df["freight_value"] = df["freight_value"].fillna(0)

# 4. Calculations

# Total Revenue (Sum of all payments for delivered orders)
total_revenue = df["payment_value"].sum()

# Total Orders
total_orders = df["order_id"].nunique()

# Average Order Value (AOV)
aov = total_revenue / total_orders if total_orders > 0 else 0

# Total Freight Value
total_freight = df["freight_value"].sum()

# Monthly Aggregation
df["month_period"] = df["order_purchase_timestamp"].dt.to_period("M")
monthly_revenue = df.groupby("month_period")["payment_value"].sum().sort_index()

# Growth Rate: (Last Month Revenue - First Month Revenue) / First Month Revenue
if len(monthly_revenue) >= 2:
    first_month_rev = monthly_revenue.iloc[0]
    last_month_rev = monthly_revenue.iloc[-1]
    growth_rate = (last_month_rev - first_month_rev) / first_month_rev
else:
    growth_rate = 0.0

# Average Monthly Growth
monthly_growth_rates = monthly_revenue.pct_change().dropna()
avg_monthly_growth = (
    monthly_growth_rates.mean() if not monthly_growth_rates.empty else 0.0
)

# 5. Display Results
print("\n" + "=" * 40)
print("       BUSINESS PERFORMANCE KPIS       ")
print("=" * 40)

print(f"{'Total Revenue:':<30} R$ {total_revenue:,.2f}")
print(f"{'Total Orders:':<30} {total_orders:,}")
print(f"{'Average Order Value (AOV):':<30} R$ {aov:,.2f}")
print(f"{'Total Freight Value:':<30} R$ {total_freight:,.2f}")
print("-" * 40)
print(f"{'Growth Rate (Overall):':<30} {growth_rate:+.2%}")
print(f"{'Avg Monthly Growth:':<30} {avg_monthly_growth:+.2%}")
print("=" * 40 + "\n")

# 6. Save to JSON
try:
    script_dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    script_dir = os.getcwd()

if os.path.basename(script_dir) == "src":
    project_root = os.path.dirname(script_dir)
else:
    project_root = script_dir

# Convert numpy types to native Python types for JSON serialization
kpi_data = {
    "total_revenue": float(total_revenue),
    "total_orders": int(total_orders),
    "average_order_value": float(aov),
    "total_freight_value": float(total_freight),
    "growth_rate_overall": float(growth_rate),
    "avg_monthly_growth": float(avg_monthly_growth),
}

output_dir = os.path.join(project_root, "output")
os.makedirs(output_dir, exist_ok=True)

output_file = os.path.join(output_dir, "00_business_basic_kpis.json")
with open(output_file, "w") as f:
    json.dump(
        {
            "meta": "Key Performance Indicators (2017+). 'growth_rate_overall' is cumulative growth decimal ((Last-First)/First), e.g. 6.72 = 672%. Monetary values in BRL.",
            "data": kpi_data,
        },
        f,
        indent=4,
    )

print(f"KPIs saved to {output_file}")

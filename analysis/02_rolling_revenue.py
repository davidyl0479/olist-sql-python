import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
import os
import json
from dotenv import load_dotenv

# 1. Connection Details
load_dotenv()
db_connection_str = os.environ.get("DB_CONNECTION_STRING")
db_connection = create_engine(db_connection_str)

# 2. Read SQL Query
# Calculate path relative to this script
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sql_file_path = os.path.join(project_root, "queries", "02_rolling_revenue.sql")

with open(sql_file_path, "r") as f:
    query = f.read()

# 3. Load Data
df = pd.read_sql(query, db_connection)

# Save data to JSON
output_dir = os.path.join(project_root, "output")
os.makedirs(output_dir, exist_ok=True)

json_str = df.to_json(orient="records", date_format="iso")
with open(os.path.join(output_dir, "02_rolling_revenue.json"), "w") as f:
    json.dump(
        {"meta": "3-Month Rolling Revenue Average", "data": json.loads(json_str)},
        f,
        indent=4,
    )

# 4. Visualization
# Ensure data types are correct for plotting
df["month"] = pd.to_datetime(df["month"])

plt.figure(figsize=(12, 6))

# Plot Actual Revenue (for context)
plt.plot(
    df["month"],
    df["total_revenue"],
    marker="o",
    linestyle="--",
    color="#95a5a6",
    alpha=0.5,
    label="Total Revenue",
)

# Plot Moving Average
plt.plot(
    df["month"],
    df["moving_avg_revenue"],
    marker="o",
    linestyle="-",
    color="#e74c3c",
    linewidth=2,
    label="3-Month Moving Average",
)

plt.title("Monthly Revenue vs 3-Month Moving Average", fontsize=14)
plt.xlabel("Month", fontsize=12)
plt.ylabel("Revenue", fontsize=12)
plt.grid(True, linestyle="--", alpha=0.7)
plt.legend()
plt.tight_layout()

plt.savefig(
    os.path.join(output_dir, "02_rolling_revenue.png"),
    metadata={
        "Title": "Rolling Revenue",
        "Description": "Monthly revenue vs 3-month moving average",
    },
)
plt.show()

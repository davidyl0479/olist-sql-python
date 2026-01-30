import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
import os
import json
from dotenv import load_dotenv

# 1. Connection Details
load_dotenv()
db_connection_str = os.environ.get("DB_CONNECTION_STRING")
db_connection = create_engine(db_connection_str)

# 2. SQL Query (From queries/05_rfm_segmentation.sql)
# Calculate path relative to this script
try:
    script_dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    script_dir = os.getcwd()

# Handle running from src directory or project root
if os.path.basename(script_dir) == "src":
    project_root = os.path.dirname(script_dir)
else:
    project_root = script_dir

sql_file_path = os.path.join(project_root, "queries", "05_rfm_segmentation.sql")

with open(sql_file_path, "r") as f:
    sql_query = f.read()

# 3. Load Data
rfm_df = pd.read_sql(sql_query, con=db_connection)

# Save data to JSON
output_dir = os.path.join(project_root, "output")
os.makedirs(output_dir, exist_ok=True)

# 1. Save Data for Segment Counts (Bar Chart)
segment_counts = rfm_df["behavior_segment"].value_counts().reset_index()
segment_counts.columns = ["behavior_segment", "count"]

json_str_counts = segment_counts.to_json(orient="records")
with open(os.path.join(output_dir, "04_rfm_segments.json"), "w") as f:
    json.dump(
        {
            "meta": "RFM Behavior Segmentation Counts. Definitions: 'Loyal Active User' (Recency < 90 days, Frequency > 1); 'Churned' (Recency > 365 days); 'Standard' (Everyone else).",
            "data": json.loads(json_str_counts),
        },
        f,
        indent=4,
    )

# 2. Save Data for Monetary Distribution (Box Plot Stats)
# Use describe() to get full box plot stats (quartiles, min, max) + sum for revenue
monetary_stats = rfm_df.groupby("behavior_segment")["monetary"].describe()
monetary_stats["total_revenue"] = rfm_df.groupby("behavior_segment")["monetary"].sum()
monetary_stats = monetary_stats.reset_index()

# Rename columns to be friendly (describe() outputs: count, mean, std, min, 25%, 50%, 75%, max)
monetary_stats.columns = [
    "behavior_segment",
    "count",
    "mean_monetary",
    "std_dev",
    "min_monetary",
    "q25_monetary",
    "median_monetary",
    "q75_monetary",
    "max_monetary",
    "total_revenue",
]

json_str_stats = monetary_stats.to_json(orient="records")
with open(os.path.join(output_dir, "04_rfm_monetary_stats.json"), "w") as f:
    json.dump(
        {
            "meta": "RFM Monetary Statistics by Behavior Segment. Includes Box Plot stats (min, q25, median, q75, max) and Total Revenue. Definitions: 'Loyal Active User' (Recency < 90 days, Frequency > 1); 'Churned' (Recency > 365 days); 'Standard' (Everyone else).",
            "data": json.loads(json_str_stats),
        },
        f,
        indent=4,
    )

# 3. Save Data for Monetary Segments (New)
monetary_segment_stats = rfm_df.groupby("monetary_segment")["monetary"].describe()
monetary_segment_stats["total_revenue"] = rfm_df.groupby("monetary_segment")[
    "monetary"
].sum()
monetary_segment_stats = monetary_segment_stats.reset_index()

monetary_segment_stats.columns = [
    "monetary_segment",
    "count",
    "mean_monetary",
    "std_dev",
    "min_monetary",
    "q25_monetary",
    "median_monetary",
    "q75_monetary",
    "max_monetary",
    "total_revenue",
]

json_str_mon_seg = monetary_segment_stats.to_json(orient="records")
with open(os.path.join(output_dir, "04_rfm_monetary_segments.json"), "w") as f:
    json.dump(
        {
            "meta": "RFM Monetary Segments Stats (Box Plot info included). Definitions: 'Bronze', 'Silver', 'Gold' are tertiles (33% quantiles) ordered by monetary value. Note: Counts are identical by design (NTILE(3) on unique customers).",
            "data": json.loads(json_str_mon_seg),
        },
        f,
        indent=4,
    )

# 4. Visualization: Bar Chart for Behavior Segments
plt.figure(figsize=(10, 6))

# Define order for consistency
order = ["Loyal Active User", "Standard", "Churned"]
existing_segments = [x for x in order if x in rfm_df["behavior_segment"].unique()]

ax = sns.countplot(
    x="behavior_segment", data=rfm_df, order=existing_segments, palette="Blues"
)

plt.title("User Segmentation: Loyal vs Churned", fontsize=16)
plt.xlabel("Segment", fontsize=12)
plt.ylabel("Number of Users", fontsize=12)

# Add definition annotation
plt.text(
    0.98,
    0.98,
    "Definitions:\nLoyal Active: Recency < 90 days, Freq > 1\nChurned: Recency > 365 days\nStandard: Everyone else",
    transform=ax.transAxes,
    ha="right",
    va="top",
    fontsize=9,
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="gray", alpha=0.9),
)

# Add count labels on top of bars
for p in ax.patches:
    height = p.get_height()
    ax.text(
        p.get_x() + p.get_width() / 2.0,
        height + 50,
        "{:1.0f}".format(height),
        ha="center",
        va="bottom",
        fontsize=10,
        fontweight="bold",
    )

plt.tight_layout()
plt.savefig(
    os.path.join(output_dir, "04_rfm_segments.png"),
    metadata={
        "Title": "RFM Segments",
        "Description": "Bar chart of user counts per RFM segment",
    },
)
plt.show()

# 6. Visualization: Total Revenue by Monetary Segment
plt.figure(figsize=(8, 6))
sns.barplot(
    x="monetary_segment",
    y="total_revenue",
    data=monetary_segment_stats,
    order=["Bronze", "Silver", "Gold"],
    palette="Blues",
)
plt.title("Total Revenue by Monetary Segment", fontsize=16)
plt.xlabel("Monetary Segment (Tertiles)", fontsize=12)
plt.ylabel("Total Revenue (BRL)", fontsize=12)

# Add definition annotation
plt.text(
    0.02,
    0.98,
    "Definitions:\nBronze/Silver/Gold are tertiles\n(33% quantiles) ordered by monetary value",
    transform=plt.gca().transAxes,
    ha="left",
    va="top",
    fontsize=9,
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="gray", alpha=0.9),
)

plt.savefig(
    os.path.join(output_dir, "04_rfm_monetary_segments.png"),
    metadata={
        "Title": "Revenue by Monetary Segment",
        "Description": "Bar chart showing total revenue contribution by Bronze/Silver/Gold segments",
    },
)
plt.show()

# 5. Visualization: Box Plot - Monetary Value Distribution by Segment
plt.figure(figsize=(10, 6))
sns.boxplot(
    x="behavior_segment",
    y="monetary",
    data=rfm_df,
    order=existing_segments,
    palette="Blues",
    showfliers=False,  # Hiding extreme outliers to focus on the typical user range
)
plt.title("Monetary Value Distribution by Segment", fontsize=16)
plt.xlabel("Segment", fontsize=12)
plt.ylabel("Monetary Value (BRL)", fontsize=12)

# Add definition annotation
plt.text(
    0.98,
    0.98,
    "Definitions:\nLoyal Active: Recency < 90 days, Freq > 1\nChurned: Recency > 365 days\nStandard: Everyone else",
    transform=plt.gca().transAxes,
    ha="right",
    va="top",
    fontsize=9,
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="gray", alpha=0.9),
)

plt.savefig(
    os.path.join(output_dir, "04_rfm_monetary_stats.png"),
    metadata={
        "Title": "RFM Monetary Distribution",
        "Description": "Box plot of monetary value per RFM segment",
    },
)
plt.show()

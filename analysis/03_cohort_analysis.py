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

# 2. SQL Query (The Data Extraction)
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

sql_file_path = os.path.join(project_root, "queries", "04_cohort_analysis.sql")

with open(sql_file_path, "r") as f:
    sql_query = f.read()

# 3. Load Data
cohort_df = pd.read_sql(sql_query, con=db_connection)

# Save data to JSON
output_dir = os.path.join(project_root, "output")
os.makedirs(output_dir, exist_ok=True)

json_str = cohort_df.to_json(orient="records", date_format="iso")
with open(os.path.join(output_dir, "03_cohort_analysis.json"), "w") as f:
    json.dump(
        {
            "meta": "Cohort Analysis Data. 'retention_rate' is a percentage (0-100 scale). Example: 0.28 means 0.28%, NOT 28%.",
            "data": json.loads(json_str),
        },
        f,
        indent=4,
    )

# 4. Turn Data into Cohort Matrix for Visualization (Raw Numbers)
# Ensure datetime for proper formatting and sorting
cohort_df["first_purchase_month"] = pd.to_datetime(cohort_df["first_purchase_month"])
cohort_df["cohort_label"] = cohort_df["first_purchase_month"].dt.strftime("%b-%Y")

cohort_pivot = cohort_df.pivot_table(
    index="cohort_label",
    columns="month_number",
    values="active_users",
    aggfunc="sum",
)

# Reindex to ensure chronological order (pivot_table sorts index alphabetically by default)
sorted_labels = cohort_df.sort_values("first_purchase_month")["cohort_label"].unique()
cohort_pivot = cohort_pivot.reindex(sorted_labels)

# 5. Visualization
plt.figure(figsize=(12, 8))
sns.heatmap(cohort_pivot, annot=True, fmt=".0f", cmap="YlGnBu")
plt.title("Cohort Analysis - User Retention")
plt.xlabel("Months Since First Purchase")
plt.ylabel("Cohort: First Purchase Month")
plt.savefig(
    os.path.join(output_dir, "03_cohort_analysis.png"),
    metadata={
        "Title": "Cohort Analysis",
        "Description": "Heatmap of user retention by cohort",
    },
)
plt.show()

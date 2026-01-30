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

# 2. Read SQL Query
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

sql_file_path = os.path.join(project_root, "queries", "00_ordervalue_and_payment.sql")

with open(sql_file_path, "r") as f:
    query = f.read()

# 3. Load Data
df = pd.read_sql(query, db_connection)

# Clean up payment_types labels (remove underscores, title case)
df["payment_types"] = df["payment_types"].str.replace("_", " ").str.title()

# 4. Filter Data
# Create a category for the difference status
threshold = 0.5
df["status"] = (
    df["difference"]
    .abs()
    .apply(
        lambda x: f"Discrepancy (>= {threshold})"
        if x >= threshold
        else f"Match (< {threshold})"
    )
)

print(f"Total orders processed: {len(df)}")

# 5. Prepare Data for Plotting
# Group by payment_types and status
plot_data = df.groupby(["payment_types", "status"]).size().unstack(fill_value=0)

# Calculate Total for sorting
plot_data["Total"] = plot_data.sum(axis=1)
plot_data = plot_data.sort_values("Total", ascending=True)

# Save processed data to JSON for reference
output_dir = os.path.join(project_root, "output")
os.makedirs(output_dir, exist_ok=True)

json_str = plot_data.to_json(orient="index")
with open(os.path.join(output_dir, "00_ordervalue_and_payment.json"), "w") as f:
    json.dump(
        {
            "meta": "Order Value vs Payment Value Discrepancies. Threshold for discrepancy is absolute difference >= 0.50 BRL. Note: Comma-separated types (e.g. 'credit_card, voucher') are valid multi-payment orders.",
            "data": json.loads(json_str),
        },
        f,
        indent=4,
    )

# 6. Visualization: Stacked Horizontal Bar Chart
# We drop 'Total' for plotting so it doesn't appear as a bar segment
ax = plot_data[[f"Match (< {threshold})", f"Discrepancy (>= {threshold})"]].plot(
    kind="barh",
    stacked=True,
    figsize=(12, 8),
    color=["#95a5a6", "#e74c3c"],  # Grey for Match, Red for Discrepancy
    width=0.8,
)

# Add count labels
match_bars = ax.containers[0]
discrepancy_bars = ax.containers[1]
max_x = plot_data["Total"].max()

for bar_m, bar_d in zip(match_bars, discrepancy_bars):
    # 1. Handle Match Label (Grey Bar)
    width_m = bar_m.get_width()
    match_label_outside = False

    if width_m > 0:
        # Place inside if wide enough (> 15% of max), otherwise just outside
        if width_m > max_x * 0.15:
            x_pos = bar_m.get_x() + width_m / 2
            ha = "center"
            color = "white"
        else:
            x_pos = bar_m.get_x() + width_m + (max_x * 0.01)
            ha = "left"
            color = "black"
            match_label_outside = True

        ax.text(
            x_pos,
            bar_m.get_y() + bar_m.get_height() / 2,
            f"{int(width_m)}",
            va="center",
            ha=ha,
            fontweight="bold",
            color=color,
        )

    # 2. Handle Discrepancy Label (Red Bar)
    width_d = bar_d.get_width()
    if width_d > 0:
        x_pos_d = bar_d.get_x() + width_d

        # If Match label is outside AND Discrepancy bar is short, shift Discrepancy label right
        extra_offset = 0
        if match_label_outside and width_d < (max_x * 0.15):
            extra_offset = (
                max_x * 0.08
            )  # Shift to avoid overlap with the black Match label

        ax.text(
            x_pos_d + extra_offset,
            bar_d.get_y() + bar_d.get_height() / 2,
            f" {int(width_d)}",
            va="center",
            fontweight="bold",
            color="#c0392b",  # Match the red tone
        )

plt.title(
    f"Total Orders by Payment Type (Highlighted: Difference >= {threshold})",
    fontsize=16,
)
plt.xlabel("Number of Orders", fontsize=12)
plt.ylabel("Payment Type(s)", fontsize=12)
plt.grid(axis="x", linestyle="--", alpha=0.7)
plt.legend(title="Order Status", loc="lower right")
plt.tight_layout()

plt.savefig(
    os.path.join(output_dir, "00_ordervalue_and_payment.png"),
    metadata={
        "Title": "Order vs Payment Discrepancy",
        "Description": "Stacked bar chart of payment discrepancies",
    },
)
plt.show()

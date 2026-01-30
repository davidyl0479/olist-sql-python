import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
import os
import geopandas as gpd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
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

sql_file_path = os.path.join(project_root, "queries", "00_customers_by_state.sql")

with open(sql_file_path, "r") as f:
    query = f.read()

# 3. Load Data
df = pd.read_sql(query, db_connection)

# 4. Map States to Coordinates (Approximate Centroids)
state_coords = {
    "AC": {"lat": -9.02, "lon": -70.81},  # Acre
    "AL": {"lat": -9.57, "lon": -36.78},  # Alagoas
    "AM": {"lat": -3.41, "lon": -65.87},  # Amazonas
    "AP": {"lat": 1.41, "lon": -51.77},  # Amapá
    "BA": {"lat": -12.57, "lon": -41.70},  # Bahia
    "CE": {"lat": -5.49, "lon": -39.32},  # Ceará
    "DF": {"lat": -15.79, "lon": -47.88},  # Distrito Federal
    "ES": {"lat": -19.18, "lon": -40.30},  # Espírito Santo
    "GO": {"lat": -15.82, "lon": -49.83},  # Goiás
    "MA": {"lat": -4.96, "lon": -45.27},  # Maranhão
    "MG": {"lat": -18.51, "lon": -44.55},  # Minas Gerais
    "MS": {"lat": -20.77, "lon": -54.78},  # Mato Grosso do Sul
    "MT": {"lat": -12.68, "lon": -56.92},  # Mato Grosso
    "PA": {"lat": -1.99, "lon": -54.93},  # Pará
    "PB": {"lat": -7.23, "lon": -36.78},  # Paraíba
    "PE": {"lat": -8.81, "lon": -36.95},  # Pernambuco
    "PI": {"lat": -7.71, "lon": -42.72},  # Piauí
    "PR": {"lat": -25.25, "lon": -52.02},  # Paraná
    "RJ": {"lat": -22.90, "lon": -43.17},  # Rio de Janeiro
    "RN": {"lat": -5.40, "lon": -36.95},  # Rio Grande do Norte
    "RO": {"lat": -11.50, "lon": -63.58},  # Rondônia
    "RR": {"lat": 2.73, "lon": -62.07},  # Roraima
    "RS": {"lat": -30.03, "lon": -51.22},  # Rio Grande do Sul
    "SC": {"lat": -27.24, "lon": -50.21},  # Santa Catarina
    "SE": {"lat": -10.57, "lon": -37.38},  # Sergipe
    "SP": {"lat": -23.55, "lon": -46.63},  # São Paulo
    "TO": {"lat": -10.17, "lon": -48.33},  # Tocantins
}

df["lat"] = df["customer_state"].apply(lambda x: state_coords.get(x, {}).get("lat"))
df["lon"] = df["customer_state"].apply(lambda x: state_coords.get(x, {}).get("lon"))

# 5. Visualization: Scatter Map
# Try to load state boundaries from a public GeoJSON for better detail
try:
    states_url = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"
    brazil = gpd.read_file(states_url)
    ax = brazil.plot(
        figsize=(12, 12), facecolor="#f4f4f4", edgecolor="#555555", linewidth=0.8
    )
except Exception as e:
    print(f"Could not load state boundaries (using country fallback): {e}")
    world = gpd.read_file(gpd.datasets.get_path("naturalearth_lowres"))
    brazil = world[world.name == "Brazil"]
    ax = brazil.plot(figsize=(12, 12), facecolor="#f4f4f4", edgecolor="#555555")

# Calculate sizes: Start with a base size and add a portion based on the count
# This ensures they are "almost all the same size" but the biggest ones stand out slightly
top_states = ["SP", "RJ", "MG"]
df_rest_mask = ~df["customer_state"].isin(top_states)
max_rest_count = df.loc[df_rest_mask, "customer_count"].max()

min_size = 500
extra_size = 2000

sizes = pd.Series(index=df.index, dtype=float)
sizes[df_rest_mask] = (
    min_size + (df.loc[df_rest_mask, "customer_count"] / max_rest_count) * extra_size
)
sizes[df["customer_state"] == "SP"] = 4000
sizes[df["customer_state"].isin(["RJ", "MG"])] = 3000

# Handle offsets for crowded states (RN, PB, PE, AL, SE) to avoid overlap
df["plot_lon"] = df["lon"]
df["plot_lat"] = df["lat"]
offset_states = ["RN", "PB", "PE", "AL", "SE"]

# Apply specific angular offsets to fan out the crowded states
# RN: 45 deg upwards (North-East)
df.loc[df["customer_state"] == "RN", "plot_lon"] += 2.5
df.loc[df["customer_state"] == "RN", "plot_lat"] += 2.5

# PB: 30 deg upwards (North-East)
df.loc[df["customer_state"] == "PB", "plot_lon"] += 3.0
df.loc[df["customer_state"] == "PB", "plot_lat"] += 1.5

# PE: Straight right (East) - keeping it horizontal to separate PB and AL
df.loc[df["customer_state"] == "PE", "plot_lon"] += 3.5

# AL: 30 deg downwards (South-East)
df.loc[df["customer_state"] == "AL", "plot_lon"] += 3.0
df.loc[df["customer_state"] == "AL", "plot_lat"] -= 1.5

# SE: 45 deg downwards (South-East)
df.loc[df["customer_state"] == "SE", "plot_lon"] += 2.5
df.loc[df["customer_state"] == "SE", "plot_lat"] -= 2.5

# SP: Shift Left and Up
df.loc[df["customer_state"] == "SP", "plot_lon"] -= 1.5
df.loc[df["customer_state"] == "SP", "plot_lat"] += 1.0

# RS: Shift Left
df.loc[df["customer_state"] == "RS", "plot_lon"] -= 1.5

# Save processed data to JSON (including plot coordinates)
output_dir = os.path.join(project_root, "output")
os.makedirs(output_dir, exist_ok=True)

json_str = df.drop(columns=["lat", "lon", "plot_lon", "plot_lat"]).to_json(
    orient="records"
)
with open(os.path.join(output_dir, "00_customers_map.json"), "w") as f:
    json.dump(
        {
            "meta": "Customer distribution by State in Brazil",
            "data": json.loads(json_str),
        },
        f,
        indent=4,
    )

for _, row in df[df["customer_state"].isin(offset_states)].iterrows():
    ax.plot(
        [row["lon"], row["plot_lon"]],
        [row["lat"], row["plot_lat"]],
        color="black",
        linewidth=1,
        zorder=1,
    )

# Split the data into "Top 3" and "Rest" to handle the color imbalance
df_top = df[df["customer_state"].isin(top_states)]
df_rest = df[~df["customer_state"].isin(top_states)]

# 1. Plot the "Rest" of the states with a Blue gradient (scaled to their range ~5500)
custom_cmap_blue = LinearSegmentedColormap.from_list(
    "CustomBlues", ["lightblue", "blue"]
)

sc_rest = ax.scatter(
    x=df_rest["plot_lon"],
    y=df_rest["plot_lat"],
    s=sizes[df_rest.index],
    c=df_rest["customer_count"],
    cmap=custom_cmap_blue,
    vmin=0,
    vmax=5500,  # Cap the scale around RS's count (5277) so the gradient is visible
    alpha=0.9,  # Less transparent (more solid)
    edgecolor="black",
    linewidth=1,
    zorder=2,
)


# 2. Plot the "Top 3" states with specific colors
def get_top_color(state):
    if state == "SP":
        return "red"
    elif state == "RJ":
        return "#cf5c00"  # Darker Orange
    else:
        return "orange"  # MG


top_colors = df_top["customer_state"].apply(get_top_color)

ax.scatter(
    x=df_top["plot_lon"],
    y=df_top["plot_lat"],
    s=sizes[df_top.index],
    c=top_colors,
    alpha=0.9,
    edgecolor="black",
    linewidth=1,
    zorder=2,
)

# Add a Colorbar (Gradient Legend)
cbar = plt.colorbar(sc_rest, ax=ax, fraction=0.03, pad=0.04)
cbar.set_label("Number of Customers", fontsize=12)
cbar.ax.tick_params(labelsize=10)

# Add state labels to the center of the bubbles
for i in range(len(df)):
    ax.text(
        df.loc[i, "plot_lon"],
        df.loc[i, "plot_lat"],
        str(df.loc[i, "customer_count"]),
        horizontalalignment="center",
        verticalalignment="center",
        size=10,
        color="white",  # White text contrasts well with the dark/colored bubbles
        weight="bold",
        zorder=3,
    )

# Add Mini Legend for Top 3 States
legend_elements = [
    Line2D(
        [0],
        [0],
        marker="o",
        color="w",
        label="São Paulo",
        markerfacecolor="red",
        markersize=15,
    ),
    Line2D(
        [0],
        [0],
        marker="o",
        color="w",
        label="Rio de Janeiro",
        markerfacecolor="#cf5c00",
        markersize=12,
    ),
    Line2D(
        [0],
        [0],
        marker="o",
        color="w",
        label="Minas Gerais",
        markerfacecolor="orange",
        markersize=12,
    ),
]
ax.legend(
    handles=legend_elements,
    loc="center",
    bbox_to_anchor=(-43, -28),
    bbox_transform=ax.transData,
    title="Top 3 States",
    frameon=False,
    fontsize=12,
    title_fontsize=14,
)

# Add Title at specific coordinates for better visibility
ax.text(
    -37,
    3,
    "Distribution of Customers\nby State (Brazil)",
    fontsize=24,
    ha="center",
    va="center",
    fontweight="bold",
    color="#2c3e50",  # Dark Slate Blue (Professional & Modern)
    fontfamily="serif",  # Serif font for an elegant look
)

ax.set_axis_off()
plt.tight_layout()

plt.savefig(
    os.path.join(output_dir, "00_customers_map.png"),
    metadata={
        "Title": "Customer Distribution Map",
        "Description": "Map showing customer counts by state in Brazil",
    },
)
plt.show()

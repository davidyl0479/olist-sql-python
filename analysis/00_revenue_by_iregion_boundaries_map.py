import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
import os
import geopandas as gpd
import requests
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
import io
import sys
import json
from dotenv import load_dotenv

# 1. Connection Details
load_dotenv()
db_connection_str = os.environ.get("DB_CONNECTION_STRING")
db_connection = create_engine(db_connection_str)

# 2. Read SQL Query
try:
    script_dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    script_dir = os.getcwd()

if os.path.basename(script_dir) == "src":
    project_root = os.path.dirname(script_dir)
else:
    project_root = script_dir

sql_file_path = os.path.join(project_root, "queries", "00_revenue_by_iregion.sql")

with open(sql_file_path, "r") as f:
    query = f.read()

# 3. Load Revenue Data
df_revenue = pd.read_sql(query, db_connection)

# 4. Fetch Geographic Boundaries (IBGE API)

# 4a. Get Mapping of ID -> Region Name
# The geometry file only has IDs (e.g., "3501"), so we need to know that "3501" is "São Paulo"
url_names = "https://servicodados.ibge.gov.br/api/v1/localidades/estados/35/regioes-intermediarias"
try:
    names_response = requests.get(url_names)
    names_response.raise_for_status()
    names_data = names_response.json()
    # Create dictionary: {'3501': 'São Paulo', ...}
    id_to_name = {str(item["id"]): item["nome"] for item in names_data}
except Exception as e:
    print(f"Error fetching region names: {e}")
    exit()

# 4b. Get Geometry (GeoJSON)
# Since the aggregate endpoint for state->intermediate regions is failing (400 Bad Request),
# we iterate through the region IDs we just fetched and get their geometries individually.
gdf_list = []

try:
    for region_id, region_name in id_to_name.items():
        # URL for specific intermediate region
        url_geo = f"https://servicodados.ibge.gov.br/api/v3/malhas/regioes-intermediarias/{region_id}?formato=application/vnd.geo%2Bjson"

        geo_response = requests.get(url_geo)
        geo_response.raise_for_status()

        gdf_chunk = gpd.read_file(io.BytesIO(geo_response.content))
        gdf_chunk["intermediate_region"] = region_name
        gdf_list.append(gdf_chunk)

    if not gdf_list:
        raise ValueError("No geometries could be fetched.")

    gdf_regions = pd.concat(gdf_list, ignore_index=True)

except Exception as e:
    print(f"Error fetching region geometry: {e}")
    sys.exit(1)

# 5. Merge Data
# Join the revenue data with the geographic data
gdf_merged = gdf_regions.merge(df_revenue, on="intermediate_region", how="left")

# Calculate Centroids for Bubble Plotting
gdf_merged["centroid"] = gdf_merged.geometry.centroid
gdf_merged["lon"] = gdf_merged["centroid"].x
gdf_merged["lat"] = gdf_merged["centroid"].y

# Save processed data to JSON
output_dir = os.path.join(project_root, "output")
os.makedirs(output_dir, exist_ok=True)

json_str = gdf_merged.drop(columns=["geometry", "centroid", "lon", "lat"]).to_json(
    orient="records", force_ascii=False
)
with open(
    os.path.join(output_dir, "00_revenue_by_iregion_boundaries_map.json"),
    "w",
    encoding="utf-8",
) as f:
    json.dump(
        {
            "meta": "Revenue distribution by Intermediate Geographic Regions in SP. Strategic focus is on regional density. Municipality-level data is intentionally excluded.",
            "data": json.loads(json_str),
        },
        f,
        indent=4,
        ensure_ascii=False,
    )

# 6. Visualization
fig, ax = plt.subplots(figsize=(14, 10))

# A. Draw the Region Limits (Boundaries)
gdf_merged.plot(
    ax=ax,
    facecolor="#f0f0f0",  # Light grey background for regions
    edgecolor="#333333",  # Dark grey for limits/boundaries
    linewidth=1.2,  # Thickness of the boundary lines
)

# B. Prepare Bubbles (Sizes and Colors)
special_regions = ["São Paulo", "Campinas"]
df_rest_mask = ~gdf_merged["intermediate_region"].isin(special_regions)

# Sizing Logic
min_size = 500
extra_size = 2000
max_revenue_rest = gdf_merged.loc[df_rest_mask, "total_revenue"].max()

sizes = pd.Series(index=gdf_merged.index, dtype=float)
sizes[df_rest_mask] = (
    min_size
    + (gdf_merged.loc[df_rest_mask, "total_revenue"] / max_revenue_rest) * extra_size
)
sizes[gdf_merged["intermediate_region"] == "São Paulo"] = 5000
sizes[gdf_merged["intermediate_region"] == "Campinas"] = 3500

# C. Plot Bubbles
# 1. Rest (Blue Gradient)
df_rest = gdf_merged[df_rest_mask]
custom_cmap_blue = LinearSegmentedColormap.from_list(
    "CustomBlues", ["lightblue", "blue"]
)

sc_rest = ax.scatter(
    x=df_rest["lon"],
    y=df_rest["lat"],
    s=sizes[df_rest.index],
    c=df_rest["total_revenue"],
    cmap=custom_cmap_blue,
    alpha=0.9,
    edgecolor="black",
    linewidth=1,
    zorder=2,
)

# 2. São Paulo (Red)
df_sp = gdf_merged[gdf_merged["intermediate_region"] == "São Paulo"]
ax.scatter(
    x=df_sp["lon"],
    y=df_sp["lat"],
    s=sizes[df_sp.index],
    c="red",
    alpha=0.9,
    edgecolor="black",
    linewidth=1,
    zorder=3,
)

# 3. Campinas (Yellow)
df_camp = gdf_merged[gdf_merged["intermediate_region"] == "Campinas"]
ax.scatter(
    x=df_camp["lon"],
    y=df_camp["lat"],
    s=sizes[df_camp.index],
    c="yellow",
    alpha=0.9,
    edgecolor="black",
    linewidth=1,
    zorder=3,
)

# D. Add Labels
for idx, row in gdf_merged.iterrows():
    if pd.isna(row["total_revenue"]):
        continue

    rev = row["total_revenue"]
    lbl = f"{rev / 1_000_000:.1f}M" if rev >= 1_000_000 else f"{rev / 1_000:.0f}K"

    # Text color logic
    txt_color = "black" if row["intermediate_region"] == "Campinas" else "white"

    ax.text(
        row["lon"],
        row["lat"],
        lbl,
        ha="center",
        va="center",
        fontsize=11,
        fontweight="bold",
        color=txt_color,
        zorder=4,
    )

# E. Add Colorbar
cbar = plt.colorbar(
    sc_rest,
    ax=ax,
    fraction=0.03,
    pad=0.04,
    shrink=0.6,
    format=FuncFormatter(lambda x, _: f"{x / 1000:.0f}K"),
)
cbar.set_label("Revenue (BRL)", fontsize=12)
cbar.ax.tick_params(labelsize=10)

# F. Add Legend for Top Regions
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
        label="Campinas",
        markerfacecolor="yellow",
        markersize=12,
    ),
]
ax.legend(
    handles=legend_elements,
    loc="lower right",
    bbox_to_anchor=(0.85, 0.54),
    bbox_transform=ax.transAxes,
    title="Top Regions",
    frameon=False,
    fontsize=13,
    title_fontsize=15,
)

# G. Add Title (Styled)
ax.text(
    0.22,
    0.3,
    "Revenue by\nIntermediate\nGeographic\nRegion (SP)",
    transform=ax.transAxes,
    fontsize=30,
    ha="center",
    va="top",
    fontweight="bold",
    color="#2c3e50",
    fontfamily="serif",
)

ax.set_axis_off()
plt.tight_layout()

output_file = os.path.join(
    project_root, "output", "00_revenue_by_iregion_boundaries_map.png"
)
plt.savefig(
    output_file,
    metadata={
        "Title": "Revenue by Region Map",
        "Description": "Map showing revenue distribution across SP intermediate regions",
    },
)
plt.show()

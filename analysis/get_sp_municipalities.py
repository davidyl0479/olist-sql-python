import requests
import json
import os
import csv
import unicodedata


def normalize_text(text):
    """
    Normalizes text: lowercase, remove accents.
    """
    nfkd_form = unicodedata.normalize("NFKD", text.lower())
    normalized_str = "".join([c for c in nfkd_form if not unicodedata.combining(c)])
    return normalized_str


def fetch_sp_data():
    """
    Fetches municipalities for the state of São Paulo (SP) and groups them
    by their Intermediate Geographic Region using the IBGE API.
    """
    state_id = 35  # São Paulo

    # Note: The standard '/estados/35/municipios' endpoint returns the old Mesoregion hierarchy.
    # To correctly group by 'Intermediate Geographic Region' (2017 division), we iterate through
    # the regions endpoint to get the authoritative grouping.
    base_url = "https://servicodados.ibge.gov.br/api/v1/localidades"
    regions_url = f"{base_url}/estados/{state_id}/regioes-intermediarias"

    print(f"Fetching Intermediate Regions from: {regions_url}")

    try:
        # 1. Fetch all Intermediate Geographic Regions for SP
        response = requests.get(regions_url)
        response.raise_for_status()
        regions = response.json()

        structured_data = {}

        print(f"Found {len(regions)} regions. Fetching municipalities for each...")

        # 2. Iterate through each region and fetch its municipalities
        for region in regions:
            region_id = region["id"]
            region_name = region["nome"]

            # Endpoint to get municipalities for a specific intermediate region
            mun_url = f"{base_url}/regioes-intermediarias/{region_id}/municipios"

            mun_response = requests.get(mun_url)
            mun_response.raise_for_status()
            municipalities = mun_response.json()

            # Extract municipality names
            mun_names = [mun["nome"] for mun in municipalities]
            structured_data[region_name] = mun_names

            print(f"  - {region_name}: {len(mun_names)} municipalities")

        # 3. Save the final structured data into a JSON and CSV file
        # Calculate path to 'output' folder relative to this script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        output_dir = os.path.join(project_root, "output")
        os.makedirs(output_dir, exist_ok=True)

        # Save JSON (Useful for other scripts)
        json_output = os.path.join(output_dir, "sp_data.json")
        with open(json_output, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "meta": "Mapping of SP Municipalities to Intermediate Regions. Reference only; revenue analysis is aggregated at the Region level.",
                    "data": structured_data,
                },
                f,
                ensure_ascii=False,
                indent=4,
            )

        # Save CSV (For Database Import via COPY)
        csv_output = os.path.join(output_dir, "sp_region_mapping.csv")
        with open(csv_output, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(
                ["city_name", "city_name_normalized", "intermediate_region"]
            )

            for region, cities in structured_data.items():
                for city in cities:
                    norm = normalize_text(city)
                    writer.writerow([city, norm, region])

        print(f"\nSuccess! Data saved to:\n - {json_output}\n - {csv_output}")

    except requests.RequestException as e:
        print(f"API Request Error: {e}")


if __name__ == "__main__":
    fetch_sp_data()

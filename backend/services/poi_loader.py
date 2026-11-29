import json
from pathlib import Path


# Path to the local GeoJSON file
DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "raw" / "tamsui_osm.geojson"


def load_pois(data_file=None):
    """Load attractions from a GeoJSON file."""

    if data_file is None:
        data_file = DATA_FILE

    # Read GeoJSON data.
    with open(data_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    pois = []
    seen_ids = set()

    for feature in data.get("features", []):
        properties = feature.get("properties", {})
        geometry = feature.get("geometry", {})

        # Get attraction name
        # Prefer Traditional Chinese names
        name = (
            properties.get("name:zh-Hant")
            or properties.get("name:zh")
            or properties.get("name")
            or properties.get("alt_name")
            or properties.get("name:en")
        )

        if not name:
            continue

        # Use recognizable attraction names
        if properties.get("alt_name") == "淡水老街":
            name = "淡水老街"

        if name == "前清淡水關稅務司官邸":
            name = "小白宮"

        # Only accept Point geometry
        if geometry.get("type") != "Point":
            continue

        coordinates = geometry.get("coordinates", [])

        if len(coordinates) < 2:
            continue

        longitude, latitude = coordinates[:2]

        # Use OSM ID when available
        poi_id = properties.get("@id") or feature.get("id")

        if not poi_id:
            poi_id = f"{name}_{latitude}_{longitude}"

        # Deduplicate POIs using their unique identifiers.
        if poi_id in seen_ids:
            continue

        seen_ids.add(poi_id)

        # Read detailed cuisine tags from OSM.
        cuisine = properties.get("cuisine", "").lower().split(";")

        # Prioritize specific beverage categories.
        if "bubble_tea" in cuisine:
            category = "bubble_tea"
        else:
            category = (
                properties.get("tourism")
                or properties.get("amenity")
                or properties.get("shop")
                or properties.get("historic")
                or properties.get("leisure")
                or "attraction"
            )

        # Preserve the original OSM opening hours.
        opening_hours = properties.get("opening_hours")

        if isinstance(opening_hours, str):
            opening_hours = opening_hours.strip() or None
        else:
            opening_hours = None

        pois.append({
            "id": str(poi_id),
            "name": name,
            "latitude": latitude,
            "longitude": longitude,
            "category": category,
            "opening_hours": opening_hours
        })

    return pois


if __name__ == "__main__":
    attractions = load_pois()

    print(f"Total POIs: {len(attractions)}")

    for poi in attractions:
        print(
            f"{poi['name']} | "
            f"{poi['latitude']}, {poi['longitude']}"
        )
import json
import time
from pathlib import Path

import osmium
from shapely import wkb
from shapely.geometry import mapping


BASE_DIR = Path(__file__).resolve().parents[1]

PBF_FILE = Path("C:/waygo_data/taiwan-latest.osm.pbf")

OUTPUT_FILE = (
    BASE_DIR / "data" / "boundaries" / "taipei_new_taipei.geojson"
)

TARGET_CITIES = {
    "臺北市": "台北市",
    "台北市": "台北市",
    "新北市": "新北市",
}


def extract_city_boundaries():
    """Extract administrative boundary geometries."""

    start = time.perf_counter()

    factory = osmium.geom.WKBFactory()
    features = []

    processor = osmium.FileProcessor(
        str(PBF_FILE)
    ).with_areas()

    for obj in processor:
        if not obj.is_area():
            continue

        if obj.from_way():
            continue

        if obj.tags.get("boundary") != "administrative":
            continue

        name = obj.tags.get("name")

        if name not in TARGET_CITIES:
            continue

        # Convert OSM area into a Shapely geometry.
        geometry = wkb.loads(
            factory.create_multipolygon(obj),
            hex=True,
        )

        if geometry.is_empty or not geometry.is_valid:
            raise ValueError(f"Invalid boundary: {name}")

        feature = {
            "type": "Feature",
            "properties": {
                "name": TARGET_CITIES[name],
                "osm_id": f"relation/{obj.orig_id()}",
                "admin_level": obj.tags.get("admin_level"),
            },
            "geometry": mapping(geometry),
        }

        features.append(feature)

        print("-" * 40)
        print("City:", TARGET_CITIES[name])
        print("OSM ID:", feature["properties"]["osm_id"])
        print("Geometry type:", geometry.geom_type)
        print("Valid geometry:", geometry.is_valid)
        print("Bounds:", geometry.bounds)

    # Ensure exactly one boundary is found for each city.
    found_cities = [
        feature["properties"]["name"]
        for feature in features
    ]

    if sorted(found_cities) != ["台北市", "新北市"]:
        raise ValueError(
            f"Unexpected city boundaries: {found_cities}"
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    data = {
        "type": "FeatureCollection",
        "features": features,
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print("-" * 40)
    print("Total boundaries:", len(features))
    print("Saved:", OUTPUT_FILE)
    print(
        "Execution time:",
        round(time.perf_counter() - start, 2),
        "seconds",
    )


if __name__ == "__main__":
    extract_city_boundaries()
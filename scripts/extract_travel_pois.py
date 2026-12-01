import json
import time
from collections import Counter
from pathlib import Path

import osmium
from shapely import wkb

from backend.config.poi_filter_config import is_travel_poi
from backend.services.boundary_service import BoundaryService


BASE_DIR = Path(__file__).resolve().parents[1]

PBF_FILE = Path("C:/waygo_data/taiwan-latest.osm.pbf")

OUTPUT_FILE = (
    BASE_DIR / "data" / "raw" / "taipei_new_taipei_osm.geojson"
)


def extract_travel_pois():
    """Extract named travel POIs within Taipei and New Taipei."""

    start = time.perf_counter()

    boundary = BoundaryService()
    factory = osmium.geom.WKBFactory()

    features = {}
    statistics = Counter()

    processor = osmium.FileProcessor(
        str(PBF_FILE)
    ).with_areas()

    for obj in processor:

        # Process nodes, ways and assembled areas.
        if not (
            obj.is_node()
            or obj.is_way()
            or obj.is_area()
        ):
            continue

        tags = dict(obj.tags)

        # Apply travel category whitelist.
        if not is_travel_poi(tags):
            continue

        # Require a usable POI name.
        name = (
            tags.get("name:zh-Hant")
            or tags.get("name:zh")
            or tags.get("name")
            or tags.get("alt_name")
            or tags.get("name:en")
        )

        if not name or not name.strip():
            statistics["missing_name"] += 1
            continue

        try:
            if obj.is_node():

                if not obj.location.valid():
                    statistics["invalid_geometry"] += 1
                    continue

                latitude = obj.location.lat
                longitude = obj.location.lon

                osm_id = f"node/{obj.id}"

            elif obj.is_area():

                geometry = wkb.loads(
                    factory.create_multipolygon(obj),
                    hex=True,
                )

                if geometry.is_empty or not geometry.is_valid:
                    statistics["invalid_geometry"] += 1
                    continue

                point = geometry.representative_point()

                latitude = point.y
                longitude = point.x

                osm_type = (
                    "way" if obj.from_way() else "relation"
                )

                osm_id = f"{osm_type}/{obj.orig_id()}"

            else:

                # Closed ways are handled as assembled areas.
                if obj.is_closed():
                    continue

                geometry = wkb.loads(
                    factory.create_linestring(obj),
                    hex=True,
                )

                if geometry.is_empty or not geometry.is_valid:
                    statistics["invalid_geometry"] += 1
                    continue

                point = geometry.interpolate(
                    0.5,
                    normalized=True,
                )

                latitude = point.y
                longitude = point.x

                osm_id = f"way/{obj.id}"

        except (RuntimeError, ValueError):
            statistics["invalid_geometry"] += 1
            continue

        # Apply administrative boundary filtering.
        if not boundary.contains_location(
            latitude,
            longitude,
        ):
            statistics["outside_boundary"] += 1
            continue

        # Prevent duplicate OSM objects.
        if osm_id in features:
            statistics["duplicate_osm_id"] += 1
            continue

        properties = {
            **tags,
            "@id": osm_id,
        }

        features[osm_id] = {
            "type": "Feature",
            "id": osm_id,
            "properties": properties,
            "geometry": {
                "type": "Point",
                "coordinates": [
                    longitude,
                    latitude,
                ],
            },
        }

        statistics["accepted"] += 1

        if statistics["accepted"] % 5000 == 0:
            print(
                "Accepted POIs:",
                statistics["accepted"],
                flush=True,
            )

    if not features:
        raise ValueError("No travel POIs extracted.")

    feature_list = list(features.values())

    data = {
        "type": "FeatureCollection",
        "features": feature_list,
    }

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Save atomically to avoid incomplete output files.
    temp_file = OUTPUT_FILE.with_suffix(".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2,
        )

    temp_file.replace(OUTPUT_FILE)

    with_hours = sum(
        1
        for feature in feature_list
        if feature["properties"].get(
            "opening_hours", ""
        ).strip()
    )

    type_counts = Counter(
        feature["id"].split("/")[0]
        for feature in feature_list
    )

    print("-" * 40)
    print("Total POIs:", len(feature_list))
    print("Nodes:", type_counts["node"])
    print("Ways:", type_counts["way"])
    print("Relations:", type_counts["relation"])
    print("With opening hours:", with_hours)
    print(
        "Opening hours coverage:",
        f"{with_hours / len(feature_list) * 100:.2f}%",
    )

    print("-" * 40)
    print("Filtering statistics:")

    for key, value in statistics.items():
        print(f"{key}: {value}")

    print("-" * 40)
    print("Saved:", OUTPUT_FILE)
    print(
        "Execution time:",
        round(time.perf_counter() - start, 2),
        "seconds",
    )


if __name__ == "__main__":
    extract_travel_pois()
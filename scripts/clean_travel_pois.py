import json
from pathlib import Path
from collections import Counter

from backend.config.poi_filter_config import (
    get_travel_poi_category,
)
from backend.config.poi_quality_config import (
    get_poi_rejection_reason,
)

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data" / "raw"
    / "taipei_new_taipei_osm.geojson"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "processed"
    / "taipei_new_taipei_cleaned.geojson"
)


def clean_travel_pois():
    # Load the original GeoJSON dataset.
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    features = data.get("features", [])

    cleaned_features = []
    rejection_counts = Counter()
    category_counts = Counter()
    rejected_categories = Counter()
    seen_ids = set()

    for feature in features:
        properties = feature.get("properties", {})

        # Resolve the preferred POI name.
        name = (
            properties.get("name:zh-Hant")
            or properties.get("name:zh")
            or properties.get("name")
            or properties.get("alt_name")
            or properties.get("name:en")
            or ""
        ).strip()

        if not name:
            rejection_counts["missing_name"] += 1
            continue

        # Apply the unified classification rules.
        category = get_travel_poi_category(properties)

        if category is None:
            rejection_counts["invalid_category"] += 1
            continue

        # Apply additional quality filters.
        reason = get_poi_rejection_reason(
            properties, category, name
        )

        if reason:
            rejection_counts[reason] += 1
            rejected_categories[category] += 1
            continue

        # Prevent duplicate OSM identifiers.
        poi_id = properties.get("@id") or feature.get("id")

        if not poi_id:
            rejection_counts["missing_id"] += 1
            continue

        poi_id = str(poi_id)

        if poi_id in seen_ids:
            rejection_counts["duplicate_id"] += 1
            continue

        seen_ids.add(poi_id)

        cleaned_features.append(feature)
        category_counts[category] += 1

    # Verify that all input records are accounted for.
    assert len(features) == (
        len(cleaned_features)
        + sum(rejection_counts.values())
    )

    # Preserve the original GeoJSON structure.
    cleaned_data = {
        "type": "FeatureCollection",
        "features": cleaned_features,
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Write atomically to protect the output file.
    temp_file = OUTPUT_FILE.with_suffix(".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(
            cleaned_data,
            file,
            ensure_ascii=False,
        )

    temp_file.replace(OUTPUT_FILE)

    # Print the cleaning summary.
    print("\n=== POI Cleaning Summary ===")
    print("Original POIs:", len(features))
    print("Accepted POIs:", len(cleaned_features))
    print("Rejected POIs:", sum(rejection_counts.values()))
    print("Unique IDs:", len(seen_ids))

    print("\n=== Rejection Reasons ===")
    for reason, count in rejection_counts.most_common():
        print(f"{reason}: {count}")

    print("\n=== Rejected Categories ===")
    for category, count in rejected_categories.most_common():
        print(f"{category}: {count}")

    print("\n=== Accepted Categories ===")
    for category, count in category_counts.most_common():
        print(f"{category}: {count}")

    print("\nOutput file:", OUTPUT_FILE)
    print("POI cleaning: PASS")


if __name__ == "__main__":
    clean_travel_pois()
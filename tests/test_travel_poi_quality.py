import json
from collections import Counter
from pathlib import Path

from backend.config.poi_filter_config import (
    is_travel_poi,
    get_travel_poi_category,
)

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data" / "raw" / "taipei_new_taipei_osm.geojson"
)


def test_travel_poi_quality():
    """Inspect extracted travel POI data quality."""

    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    features = data["features"]

    category_counts = Counter()
    opening_hours_counts = Counter()
    category_samples = {}
    seen_ids = set()

    duplicate_count = 0
    rejected_count = 0

    for feature in features:
        tags = feature["properties"]
        osm_id = feature["id"]

        if osm_id in seen_ids:
            duplicate_count += 1

        seen_ids.add(osm_id)

        if not is_travel_poi(tags):
            rejected_count += 1

        category = get_travel_poi_category(tags) or "unknown"
        category_counts[category] += 1

        if tags.get("opening_hours", "").strip():
            opening_hours_counts[category] += 1

        name = (
            tags.get("name:zh-Hant")
            or tags.get("name:zh")
            or tags.get("name")
            or tags.get("alt_name")
            or tags.get("name:en")
        )

        samples = category_samples.setdefault(
            category, []
        )

        if len(samples) < 3:
            samples.append(name)

    print("=" * 60)
    print("TRAVEL POI QUALITY REPORT")
    print("=" * 60)

    print("Total POIs:", len(features))
    print("Unique OSM IDs:", len(seen_ids))
    print("Duplicate OSM IDs:", duplicate_count)
    print("Rejected by whitelist:", rejected_count)

    print("=" * 60)
    print("CATEGORY DISTRIBUTION")
    print("=" * 60)

    for category, count in category_counts.most_common():

        hours = opening_hours_counts[category]
        coverage = hours / count * 100

        print("-" * 60)
        print("Category:", category)
        print("Count:", count)
        print("With opening hours:", hours)
        print("Coverage:", f"{coverage:.2f}%")
        print("Samples:", category_samples[category])

    print("=" * 60)

    assert duplicate_count == 0
    assert rejected_count == 0

    print("Basic quality checks: PASSED")


if __name__ == "__main__":
    test_travel_poi_quality()
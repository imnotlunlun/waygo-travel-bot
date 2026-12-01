import math
from pathlib import Path
from collections import defaultdict

from backend.services.poi_loader import load_pois

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data" / "processed"
    / "taipei_new_taipei_cleaned.geojson"
)

DISTANCE_THRESHOLD_METERS = 30


def normalize_name(name):
    """Normalize names for duplicate detection."""
    return "".join(name.casefold().split())


def calculate_distance_meters(poi_a, poi_b):
    """Calculate straight-line distance using Haversine."""
    earth_radius = 6371000

    lat1 = math.radians(poi_a["latitude"])
    lat2 = math.radians(poi_b["latitude"])

    delta_lat = lat2 - lat1
    delta_lon = math.radians(
        poi_b["longitude"] - poi_a["longitude"]
    )

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    a = min(1.0, max(0.0, a))

    return 2 * earth_radius * math.asin(math.sqrt(a))


def check_duplicate_pois():
    pois = load_pois(DATA_FILE)

    groups = defaultdict(list)
    duplicate_pairs = []

    # Group POIs by normalized name and category.
    for poi in pois:
        key = (
            normalize_name(poi["name"]),
            poi["category"],
        )

        groups[key].append(poi)

    # Compare nearby POIs within each group.
    for group in groups.values():
        if len(group) < 2:
            continue

        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                poi_a = group[i]
                poi_b = group[j]

                distance = calculate_distance_meters(
                    poi_a, poi_b
                )

                if distance <= DISTANCE_THRESHOLD_METERS:
                    duplicate_pairs.append(
                        (poi_a, poi_b, distance)
                    )

    print("\n=== Duplicate POI Check ===")
    print("Total POIs:", len(pois))
    print("Unique IDs:", len(set(p["id"] for p in pois)))
    print("Potential duplicate pairs:", len(duplicate_pairs))

    print("\n=== Sample Duplicate Pairs ===")

    for poi_a, poi_b, distance in duplicate_pairs[:20]:
        print(
            f"{poi_a['name']} | "
            f"{poi_a['category']} | "
            f"{poi_a['id']} / {poi_b['id']} | "
            f"{distance:.2f} m"
        )

    print("\nDuplicate inspection: COMPLETE")


if __name__ == "__main__":
    check_duplicate_pois()
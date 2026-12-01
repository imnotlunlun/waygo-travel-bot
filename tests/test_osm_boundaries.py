from pathlib import Path
import time

import osmium


PBF_FILE = Path("C:/waygo_data/taiwan-latest.osm.pbf")

TARGET_NAMES = {
    "臺北市",
    "台北市",
    "新北市",
}


def test_city_boundaries():
    """Find administrative boundary relations for Taipei and New Taipei."""

    start = time.perf_counter()
    count = 0

    processor = osmium.FileProcessor(
        str(PBF_FILE),
        osmium.osm.RELATION,
    )

    for obj in processor:
        if obj.tags.get("boundary") != "administrative":
            continue

        name = obj.tags.get("name")

        if name not in TARGET_NAMES:
            continue

        print("-" * 40)
        print("OSM ID:", f"relation/{obj.id}")
        print("Name:", name)
        print("Admin level:", obj.tags.get("admin_level"))
        print("Type:", obj.tags.get("type"))
        print("Members:", len(obj.members))

        count += 1

    print("-" * 40)
    print("Matched boundaries:", count)
    print(
        "Execution time:",
        round(time.perf_counter() - start, 2),
        "seconds",
    )


if __name__ == "__main__":
    test_city_boundaries()
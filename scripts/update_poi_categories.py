"""Safely update existing WAYGO POI categories."""

import psycopg

from scripts.import_pois import DATABASE_URL
from backend.services.poi_loader import load_pois


def update_poi_categories(data_file, apply=False):
    """Update existing POI categories by OSM ID."""

    pois = load_pois(data_file)

    # Select only confirmed bubble tea shops.
    targets = [
        poi for poi in pois
        if poi.get("category") == "bubble_tea"
    ]

    print(f"Target POIs: {len(targets)}")

    updated_count = 0

    with psycopg.connect(DATABASE_URL, connect_timeout=10) as conn:
        with conn.cursor() as cursor:
            for poi in targets:
                osm_id = str(poi["id"])

                # Update only existing cafe records.
                cursor.execute(
                    """
                    UPDATE pois
                    SET category = %s
                    WHERE osm_id = %s
                      AND category = 'cafe'
                    RETURNING id, name;
                    """,
                    ("bubble_tea", osm_id),
                )

                result = cursor.fetchone()

                if result:
                    updated_count += 1
                    print(f"{result[0]} | {result[1]}: cafe -> bubble_tea")

        # Roll back all changes in preview mode.
        if not apply:
            conn.rollback()
            print("Preview mode: no changes saved.")
        else:
            conn.commit()
            print("Database update completed.")

    print(f"Matched POIs: {updated_count}")


if __name__ == "__main__":
    update_poi_categories(
        "data/raw/tamsui_explore_osm.geojson",
        apply=False,
    )
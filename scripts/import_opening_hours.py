from pathlib import Path

from backend.services.poi_loader import load_pois
from backend.repositories.itinerary_repository import (
    get_database_connection,
)


DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"


def main():
    opening_hours_by_id = {}
    conflicting_ids = set()

    # Collect opening hours from the cleaned regional dataset.
    for data_file in [DATA_DIR / "taipei_new_taipei_cleaned.geojson"]:
        for poi in load_pois(data_file):
            osm_id = poi["id"]
            opening_hours = poi["opening_hours"]

            if not opening_hours:
                continue

            # Detect conflicting values across source files.
            if (
                osm_id in opening_hours_by_id
                and opening_hours_by_id[osm_id] != opening_hours
            ):
                conflicting_ids.add(osm_id)

            opening_hours_by_id[osm_id] = opening_hours

    updated_count = 0
    unmatched_count = 0
    unchanged_count = 0

    # Update existing POIs without inserting new records.
    with get_database_connection() as conn:
        with conn.cursor() as cur:
            for osm_id, opening_hours in opening_hours_by_id.items():
                if osm_id in conflicting_ids:
                    continue

                cur.execute("""
                    UPDATE pois
                    SET opening_hours = %s
                    WHERE osm_id = %s
                      AND opening_hours IS NULL;
                """, (opening_hours, osm_id))

                if cur.rowcount > 0:
                    updated_count += cur.rowcount
                else:
                    cur.execute("""
                        SELECT 1 FROM pois
                        WHERE osm_id = %s;
                    """, (osm_id,))

                    if cur.fetchone():
                        unchanged_count += 1
                    else:
                        unmatched_count += 1

            # Calculate actual database coverage.
            cur.execute("""
                SELECT COUNT(*), COUNT(opening_hours)
                FROM pois;
            """)

            total_pois, pois_with_hours = cur.fetchone()

    coverage = (
        pois_with_hours / total_pois * 100
        if total_pois else 0
    )

    print("Opening hours import completed.")
    print(f"Unique source POIs: {len(opening_hours_by_id)}")
    print(f"Conflicting POIs skipped: {len(conflicting_ids)}")
    print(f"Updated POIs: {updated_count}")
    print(f"Unchanged POIs: {unchanged_count}")
    print(f"Unmatched POIs: {unmatched_count}")
    print(f"Total database POIs: {total_pois}")
    print(f"POIs with opening hours: {pois_with_hours}")
    print(f"Database coverage: {coverage:.2f}%")


if __name__ == "__main__":
    main()
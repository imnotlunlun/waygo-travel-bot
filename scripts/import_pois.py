"""Import WAYGO attractions into PostgreSQL."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

from backend.services.poi_loader import load_pois


# Load database configuration
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not configured.")


def import_pois(data_file=None):
    """Import attractions from a selected GeoJSON file."""

    pois = load_pois(data_file)

    print(f"Loaded {len(pois)} attractions from GeoJSON.")

    if not pois:
        print("No attractions found. Import cancelled.")
        return

    imported_count = 0

    # Prepare POI records for batch insertion.
    records = [
        (
            str(poi["id"]),
            poi["name"],
            poi["latitude"],
            poi["longitude"],
            poi.get("category"),
            poi.get("opening_hours"),
        )
        for poi in pois
    ]

    with psycopg.connect(DATABASE_URL, connect_timeout=10) as conn:
        with conn.cursor() as cursor:

            # Insert POIs without overwriting existing records.
            cursor.executemany(
                """
                INSERT INTO pois (
                    osm_id,
                    name,
                    latitude,
                    longitude,
                    category,
                    opening_hours
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (osm_id) DO NOTHING;
                """,
                records,
            )

            imported_count = cursor.rowcount

    skipped_count = len(records) - imported_count

    print(f"Existing attractions skipped: {skipped_count}")

    print(f"New attractions imported: {imported_count}")
    print("Import completed successfully!")


if __name__ == "__main__":
    import_pois()
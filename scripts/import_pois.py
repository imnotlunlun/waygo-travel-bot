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

    with psycopg.connect(DATABASE_URL, connect_timeout=10) as conn:
        with conn.cursor() as cursor:

            for poi in pois:
                osm_id = str(poi["id"])

                cursor.execute(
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
                    (
                        osm_id,
                        poi["name"],
                        poi["latitude"],
                        poi["longitude"],
                        poi.get("category"),
                        poi.get("opening_hours"),
                    ),
                )

                imported_count += cursor.rowcount

    print(f"New attractions imported: {imported_count}")
    print("Import completed successfully!")


if __name__ == "__main__":
    import_pois()
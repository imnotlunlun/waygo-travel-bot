"""Read WAYGO attractions from PostgreSQL."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row


# Load database configuration
load_dotenv(Path(__file__).resolve().parent / ".env")


def get_all_pois():
    """Return all attractions stored in PostgreSQL."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    with psycopg.connect(
        database_url,
        connect_timeout=10,
        row_factory=dict_row,
    ) as conn:

        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    osm_id,
                    name,
                    latitude,
                    longitude,
                    category
                FROM pois
                ORDER BY id;
                """
            )

            return cursor.fetchall()


if __name__ == "__main__":
    pois = get_all_pois()

    print(f"Total database POIs: {len(pois)}")

    for poi in pois[:5]:
        print(f"{poi['id']}. {poi['name']}")
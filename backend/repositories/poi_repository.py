"""Read WAYGO attractions from PostgreSQL."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row


# Load database configuration
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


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

def get_pois_by_ids(poi_ids):
    """Return POIs matching the specified database IDs."""

    if not poi_ids:
        return []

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
                WHERE id = ANY(%s)
                ORDER BY id;
                """,
                (list(poi_ids),),
            )

            return cursor.fetchall()

def get_nearby_pois(
    latitude,
    longitude,
    radius_km=3,
    exclude_artwork=False,
    categories=None,
):
    """Return nearby POIs sorted by geographic distance."""

    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ValueError("Invalid latitude or longitude.")

    if radius_km <= 0:
        raise ValueError("Search radius must be positive.")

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
                SELECT *
                FROM (
                    SELECT
                        id,
                        osm_id,
                        name,
                        latitude,
                        longitude,
                        category,
                        6371.0 * 2 * ASIN(
                            SQRT(
                                LEAST(
                                    1.0,
                                    POWER(
                                        SIN(RADIANS(latitude - %s) / 2),
                                        2
                                    )
                                    +
                                    COS(RADIANS(%s))
                                    * COS(RADIANS(latitude))
                                    * POWER(
                                        SIN(RADIANS(longitude - %s) / 2),
                                        2
                                    )
                                )
                            )
                        ) AS distance_km
                    FROM pois
                    WHERE latitude IS NOT NULL
                        AND longitude IS NOT NULL
                        AND (
                            NOT %s
                            OR category IS DISTINCT FROM 'artwork'
                        )
                        AND (
                            %s::text[] IS NULL
                            OR category = ANY(%s::text[])
                        )
                    )AS nearby
                    WHERE distance_km <= %s
                    ORDER BY distance_km ASC, id ASC;
                """,
                (latitude, latitude, longitude, exclude_artwork, categories, categories, radius_km),
            )

            return cursor.fetchall()




if __name__ == "__main__":
    pois = get_all_pois()

    print(f"Total database POIs: {len(pois)}")

    for poi in pois[:5]:
        print(f"{poi['id']}. {poi['name']}")
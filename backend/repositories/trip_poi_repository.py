
"""Manage selected POIs for WAYGO trips."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row


# Load environment variables
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def add_poi_to_trip(user_id, trip_id, poi_id):
    """Add a POI only when the trip belongs to the user."""

    if not user_id or not trip_id or not poi_id:
        raise ValueError(
            "User ID, trip ID, and POI ID are required."
        )

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    with psycopg.connect(
        database_url,
        connect_timeout=10,
        row_factory=dict_row,
    ) as conn:
        with conn.cursor() as cursor:

            # Verify trip ownership.
            cursor.execute(
                """
                SELECT id, name
                FROM trips
                WHERE id = %s AND user_id = %s;
                """,
                (trip_id, user_id),
            )

            trip = cursor.fetchone()

            if not trip:
                return {
                    "status": "trip_not_found",
                    "trip": None,
                    "poi": None,
                }

            # Verify that the POI exists.
            cursor.execute(
                """
                SELECT id, name
                FROM pois
                WHERE id = %s;
                """,
                (poi_id,),
            )

            poi = cursor.fetchone()

            if not poi:
                return {
                    "status": "poi_not_found",
                    "trip": trip,
                    "poi": None,
                }

            # Add the POI without creating duplicates.
            cursor.execute(
                """
                INSERT INTO trip_pois (trip_id, poi_id)
                VALUES (%s, %s)
                ON CONFLICT (trip_id, poi_id)
                DO NOTHING
                RETURNING id;
                """,
                (trip_id, poi_id),
            )

            inserted = cursor.fetchone()

            return {
                "status": (
                    "added" if inserted else "already_exists"
                ),
                "trip": trip,
                "poi": poi,
            }


def get_trip_pois(user_id, trip_id):
    """Get selected POIs for a trip owned by the user."""

    if not user_id or not trip_id:
        raise ValueError("User ID and trip ID are required.")

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    with psycopg.connect(
        database_url,
        connect_timeout=10,
        row_factory=dict_row,
    ) as conn:
        with conn.cursor() as cursor:

            # Verify trip ownership before reading POIs.
            cursor.execute(
                """
                SELECT id
                FROM trips
                WHERE id = %s AND user_id = %s;
                """,
                (trip_id, user_id),
            )

            if not cursor.fetchone():
                return None

            # Get all POIs selected for this trip.
            cursor.execute(
                """
                SELECT
                    p.id,
                    p.name,
                    p.latitude,
                    p.longitude,
                    p.category,
                    tp.created_at AS added_at
                FROM trip_pois AS tp
                JOIN pois AS p
                    ON tp.poi_id = p.id
                WHERE tp.trip_id = %s
                ORDER BY tp.created_at ASC, tp.id ASC;
                """,
                (trip_id,),
            )

            return cursor.fetchall()

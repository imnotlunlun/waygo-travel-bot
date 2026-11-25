
"""Database operations for WAYGO itineraries."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# Load environment variables from the project directory.
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def get_database_connection():
    """Create a PostgreSQL database connection."""
    database_url = os.environ["DATABASE_URL"]
    return psycopg.connect(database_url)


def save_optimized_itinerary(trip_id, ordered_locations, total_walking_minutes):
    """Save an optimized itinerary and retain one previous version."""

    if not ordered_locations:
        raise ValueError("An itinerary must contain at least one POI.")

    poi_ids = [location["id"] for location in ordered_locations]

    if len(poi_ids) != len(set(poi_ids)):
        raise ValueError("Duplicate POIs are not allowed.")

    with get_database_connection() as conn:
        with conn.cursor() as cursor:
            # Serialize itinerary updates for the same trip.
            cursor.execute(
                "SELECT id FROM trips WHERE id = %s FOR UPDATE",
                (trip_id,),
            )

            if cursor.fetchone() is None:
                raise ValueError("Trip not found.")

            # Determine the next version number.
            cursor.execute(
                """
                SELECT COALESCE(MAX(version_number), 0)
                FROM itineraries
                WHERE trip_id = %s
                """,
                (trip_id,),
            )
            next_version = cursor.fetchone()[0] + 1

            # Remove the oldest previous version.
            cursor.execute(
                """
                DELETE FROM itineraries
                WHERE trip_id = %s AND status = 'previous'
                """,
                (trip_id,),
            )

            # Move the current version to previous.
            cursor.execute(
                """
                UPDATE itineraries
                SET status = 'previous'
                WHERE trip_id = %s AND status = 'current'
                """,
                (trip_id,),
            )

            # Create the new current itinerary.
            cursor.execute(
                """
                INSERT INTO itineraries (
                    trip_id,
                    version_number,
                    status,
                    total_walking_minutes
                )
                VALUES (%s, %s, 'current', %s)
                RETURNING id
                """,
                (trip_id, next_version, total_walking_minutes),
            )

            itinerary_id = cursor.fetchone()[0]

            # Save the optimized POI order.
            for stop_order, poi_id in enumerate(poi_ids, start=1):
                cursor.execute(
                    """
                    INSERT INTO itinerary_items (
                        itinerary_id,
                        poi_id,
                        stop_order
                    )
                    VALUES (%s, %s, %s)
                    """,
                    (itinerary_id, poi_id, stop_order),
                )

        # Commit all changes together.
        conn.commit()

    return itinerary_id


def get_current_itinerary(trip_id):
    """Retrieve the current optimized itinerary for a trip."""

    with get_database_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    i.id,
                    i.version_number,
                    i.total_walking_minutes,
                    ii.stop_order,
                    p.id,
                    p.name,
                    p.latitude,
                    p.longitude
                FROM itineraries AS i
                JOIN itinerary_items AS ii
                    ON ii.itinerary_id = i.id
                JOIN pois AS p
                    ON p.id = ii.poi_id
                WHERE i.trip_id = %s
                  AND i.status = 'current'
                ORDER BY i.version_number DESC, ii.stop_order
                """,
                (trip_id,),
            )

            rows = cursor.fetchall()

    if not rows:
        return None

    return {
        "itinerary_id": rows[0][0],
        "version_number": rows[0][1],
        "total_walking_minutes": rows[0][2],
        "ordered_locations": [
            {
                "stop_order": row[3],
                "id": row[4],
                "name": row[5],
                "latitude": row[6],
                "longitude": row[7],
            }
            for row in rows
        ],
    }


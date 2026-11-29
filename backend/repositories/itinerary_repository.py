
"""Database operations for WAYGO itineraries."""

import os
from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb
from dotenv import load_dotenv


# Load environment variables from the project directory.
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def get_database_connection():
    """Create a PostgreSQL database connection."""
    database_url = os.environ["DATABASE_URL"]
    return psycopg.connect(database_url)


def save_optimized_itinerary(
    trip_id,
    ordered_locations,
    total_walking_minutes,
    total_walking_distance_km=None,
    total_visit_minutes=None,
    total_trip_minutes=None,
):
    """Save an optimized itinerary and retain one previous version."""

    if not ordered_locations:
        raise ValueError("An itinerary must contain at least one POI.")

    # Separate the optional external start from selected POIs.
    start_location = None
    poi_locations = ordered_locations

    if ordered_locations[0].get("id") is None:
        start_location = ordered_locations[0]
        poi_locations = ordered_locations[1:]

    if not poi_locations:
        raise ValueError("An itinerary must contain at least one POI.")

    poi_ids = [location["id"] for location in poi_locations]

    if any(poi_id is None for poi_id in poi_ids):
        raise ValueError("Only the starting location may have no POI ID.")

    # Prepare optional starting location fields.
    start_latitude = None
    start_longitude = None
    start_name = None

    if start_location is not None:
        start_latitude = float(start_location["latitude"])
        start_longitude = float(start_location["longitude"])
        start_name = start_location.get("name") or "指定出發位置"

        if not (
            -90 <= start_latitude <= 90
            and -180 <= start_longitude <= 180
        ):
            raise ValueError("Invalid starting coordinates.")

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
                    total_walking_minutes,
                    total_walking_distance_km,
                    total_visit_minutes,
                    total_trip_minutes,
                    start_latitude,
                    start_longitude,
                    start_name
                )
                VALUES (
                    %s, %s, 'current', %s, %s, %s,
                    %s, %s, %s, %s
                )
                RETURNING id
                """,
                (
                    trip_id,
                    next_version,
                    total_walking_minutes,
                    total_walking_distance_km,
                    total_visit_minutes,
                    total_trip_minutes,
                    start_latitude,
                    start_longitude,
                    start_name,
                ),
            )

            itinerary_id = cursor.fetchone()[0]

            # Save the optimized POI order and travel details.
            for stop_order, location in enumerate(
                poi_locations, start=1
            ):
                # Convert route coordinates into PostgreSQL JSONB.
                geometry = location.get("route_geometry")

                cursor.execute(
                    """
                    INSERT INTO itinerary_items (
                        itinerary_id,
                        poi_id,
                        stop_order,
                        visit_duration_minutes,
                        distance_from_previous_km,
                        walking_minutes_from_previous,
                        route_geometry
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        itinerary_id,
                        location["id"],
                        stop_order,
                        location.get("visit_duration_minutes"),
                        location.get("distance_from_previous_km"),
                        location.get("walking_minutes_from_previous"),
                        Jsonb(geometry) if geometry is not None else None,
                    ),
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
                    p.longitude,
                    i.start_latitude,
                    i.start_longitude,
                    i.start_name,
                    i.total_walking_distance_km,
                    i.total_visit_minutes,
                    i.total_trip_minutes,
                    ii.visit_duration_minutes,
                    ii.distance_from_previous_km,
                    ii.walking_minutes_from_previous,
                    ii.route_geometry,
                    p.category,
                    p.opening_hours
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

    # Build the ordered POI list.
    ordered_locations = [
        {
            "stop_order": row[3],
            "id": row[4],
            "name": row[5],
            "latitude": row[6],
            "longitude": row[7],
            "visit_duration_minutes": row[14],
            "distance_from_previous_km": row[15],
            "walking_minutes_from_previous": row[16],
            "route_geometry": row[17],
            "category": row[18],
            "opening_hours": row[19],
        }
        for row in rows
    ]

    # Restore the optional external starting location.
    if rows[0][8] is not None and rows[0][9] is not None:
        ordered_locations.insert(
            0,
            {
                "stop_order": 0,
                "id": None,
                "name": rows[0][10] or "指定出發位置",
                "latitude": rows[0][8],
                "longitude": rows[0][9],
                "visit_duration_minutes": 0,
                "distance_from_previous_km": 0.0,
                "walking_minutes_from_previous": 0.0,
                "route_geometry": None,
                "category": None,
                "opening_hours": None,
            },
        )

    return {
        "itinerary_id": rows[0][0],
        "version_number": rows[0][1],
        "total_walking_minutes": rows[0][2],
        "total_walking_distance_km": rows[0][11],
        "total_visit_minutes": rows[0][12],
        "total_trip_minutes": rows[0][13],
        "ordered_locations": ordered_locations,
    }


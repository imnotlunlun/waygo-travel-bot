"""Manage WAYGO conversation states in PostgreSQL."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# Load environment variables
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def get_conversation_state(user_id):
    """Get the current conversation state for a user."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    with psycopg.connect(database_url, connect_timeout=10) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT state
                FROM user_conversation_states
                WHERE user_id = %s;
                """,
                (user_id,),
            )

            result = cursor.fetchone()

    return result[0] if result else "idle"


def set_conversation_state(
    user_id,
    state,
    pending_trip_id=None,
    pending_poi_id=None,
):
    """Create or update a user's conversation state."""

    if state not in (
        "idle",
        "awaiting_trip_name",
        "awaiting_trip_location",
        "awaiting_route_start",
        "awaiting_visit_duration",
    ):
        raise ValueError("Invalid conversation state.")

    if state == "awaiting_route_start":
        if pending_trip_id is None or pending_trip_id <= 0:
            raise ValueError("A pending trip ID is required.")
        pending_poi_id = None
    elif state == "awaiting_visit_duration":
        if (
            pending_trip_id is None
            or pending_trip_id <= 0
            or pending_poi_id is None
            or pending_poi_id <= 0
        ):
            raise ValueError(
                "Pending trip and POI IDs are required."
            )
    else:
        pending_trip_id = None
        pending_poi_id = None

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    with psycopg.connect(database_url, connect_timeout=10) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO user_conversation_states (
                    user_id,
                    state,
                    pending_trip_id,
                    pending_poi_id
                )
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (user_id)
                DO UPDATE SET
                    state = EXCLUDED.state,
                    pending_trip_id = EXCLUDED.pending_trip_id,
                    pending_poi_id = EXCLUDED.pending_poi_id,
                    updated_at = CURRENT_TIMESTAMP;
                """,
                (user_id, state, pending_trip_id, pending_poi_id),
            )

def get_pending_visit_duration_target(user_id):
    """Get the trip and POI awaiting a custom stay duration."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    with psycopg.connect(database_url, connect_timeout=10) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT pending_trip_id, pending_poi_id
                FROM user_conversation_states
                WHERE user_id = %s
                    AND state = 'awaiting_visit_duration';
                """,
                (user_id,),
            )

            result = cursor.fetchone()

    if not result:
        return None

    return {"trip_id": result[0], "poi_id": result[1]}

def get_pending_trip_id(user_id):
    """Get the trip associated with a pending route start."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    with psycopg.connect(database_url, connect_timeout=10) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT pending_trip_id
                FROM user_conversation_states
                WHERE user_id = %s
                    AND state = 'awaiting_route_start';
                """,
                (user_id,),
            )
            result = cursor.fetchone()

    return result[0] if result else None
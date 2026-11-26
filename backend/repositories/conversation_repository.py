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


def set_conversation_state(user_id, state, pending_trip_id=None):
    """Create or update a user's conversation state."""

    if state not in (
        "idle",
        "awaiting_trip_name",
        "awaiting_trip_location",
        "awaiting_route_start",
    ):
        raise ValueError("Invalid conversation state.")

    # Require a trip reference when waiting for a route start.
    if state == "awaiting_route_start":
        if pending_trip_id is None or pending_trip_id <= 0:
            raise ValueError("A pending trip ID is required.")
    else:
        pending_trip_id = None
    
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
                    pending_trip_id
                )
                VALUES (%s, %s, %s)
                ON CONFLICT (user_id)
                DO UPDATE SET
                    state = EXCLUDED.state,
                    pending_trip_id = EXCLUDED.pending_trip_id,
                    updated_at = CURRENT_TIMESTAMP;
                """,
                (user_id, state, pending_trip_id),
            )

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
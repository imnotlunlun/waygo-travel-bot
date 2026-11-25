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


def set_conversation_state(user_id, state):
    """Create or update a user's conversation state."""

    if state not in (
        "idle",
        "awaiting_trip_name",
        "awaiting_trip_location",
    ):
        raise ValueError("Invalid conversation state.")
    
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    with psycopg.connect(database_url, connect_timeout=10) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO user_conversation_states (
                    user_id,
                    state
                )
                VALUES (%s, %s)
                ON CONFLICT (user_id)
                DO UPDATE SET
                    state = EXCLUDED.state,
                    updated_at = CURRENT_TIMESTAMP;
                """,
                (user_id, state),
            )
"""Manage WAYGO trips in PostgreSQL."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row


# Load database configuration
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def create_trip(user_id, trip_name):
    """Create a draft trip for a registered user."""

    if not user_id:
        raise ValueError("User ID is required.")

    trip_name = trip_name.strip()

    if not trip_name:
        raise ValueError("Trip name cannot be empty.")

    if len(trip_name) > 150:
        raise ValueError("Trip name cannot exceed 150 characters.")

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
                INSERT INTO trips (user_id, name)
                VALUES (%s, %s)
                RETURNING id, user_id, name, status, created_at;
                """,
                (user_id, trip_name),
            )

            return cursor.fetchone()

def get_user_trips(user_id):
    """Return all trips belonging to a specific user."""

    if not user_id:
        raise ValueError("User ID is required.")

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
                    name,
                    destination,
                    start_date,
                    end_date,
                    status,
                    created_at
                FROM trips
                WHERE user_id = %s
                ORDER BY created_at DESC, id DESC;
                """,
                (user_id,),
            )

            return cursor.fetchall()


def select_user_trip(user_id, trip_id):
    """Select a trip only if it belongs to the current user."""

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

            # Verify that the trip belongs to the user.
            cursor.execute(
                """
                SELECT id, name, status
                FROM trips
                WHERE id = %s AND user_id = %s;
                """,
                (trip_id, user_id),
            )

            trip = cursor.fetchone()

            if not trip:
                return None

            # Save the selected trip as the active trip.
            cursor.execute(
                """
                INSERT INTO user_conversation_states (
                    user_id,
                    state,
                    active_trip_id
                )
                VALUES (%s, 'idle', %s)
                ON CONFLICT (user_id)
                DO UPDATE SET
                    active_trip_id = EXCLUDED.active_trip_id,
                    updated_at = CURRENT_TIMESTAMP;
                """,
                (user_id, trip_id),
            )

            return trip


def get_active_trip(user_id):
    """Get the currently selected trip for a user."""

    if not user_id:
        raise ValueError("User ID is required.")

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    with psycopg.connect(
        database_url,
        connect_timeout=10,
        row_factory=dict_row,
    ) as conn:
        with conn.cursor() as cursor:

            # Read the active trip and verify its ownership.
            cursor.execute(
                """
                SELECT
                    t.id,
                    t.user_id,
                    t.name,
                    t.destination,
                    t.start_date,
                    t.end_date,
                    t.status
                FROM user_conversation_states AS s
                JOIN trips AS t
                    ON s.active_trip_id = t.id
                WHERE
                    s.user_id = %s
                    AND t.user_id = %s;
                """,
                (user_id, user_id),
            )

            return cursor.fetchone()

def get_user_trip(user_id, trip_id):
    """Get a specific trip and verify its ownership."""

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

            # Read the requested trip and verify its ownership.
            cursor.execute(
                """
                SELECT
                    id,
                    user_id,
                    name,
                    destination,
                    start_date,
                    end_date,
                    status
                FROM trips
                WHERE id = %s
                    AND user_id = %s;
                """,
                (trip_id, user_id),
            )

            return cursor.fetchone()

def delete_user_trip(user_id, trip_id):
    """Delete a trip only if it belongs to the specified user."""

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
            # Verify ownership and delete the trip atomically.
            cursor.execute(
                """
                DELETE FROM trips
                WHERE id = %s AND user_id = %s
                RETURNING id, name;
                """,
                (trip_id, user_id),
            )

            return cursor.fetchone()

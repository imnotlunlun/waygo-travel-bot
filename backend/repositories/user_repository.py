"""Manage WAYGO users in PostgreSQL."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# Load environment variables
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def get_or_create_user(line_user_id):
    """Return an existing user ID or create a new user."""

    if not line_user_id:
        raise ValueError("LINE user ID is required.")

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    with psycopg.connect(
        database_url,
        connect_timeout=10,
    ) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO users (line_user_id)
                VALUES (%s)
                ON CONFLICT (line_user_id)
                DO UPDATE SET
                    updated_at = CURRENT_TIMESTAMP
                RETURNING id;
                """,
                (line_user_id,),
            )

            user_id = cursor.fetchone()[0]

    return user_id
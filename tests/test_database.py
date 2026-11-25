"""Test the connection to the WAYGO PostgreSQL database."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


def main():
    """Verify database connectivity and list existing tables."""

    # Load environment variables.
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    # Connect to PostgreSQL.
    try:
        with psycopg.connect(database_url, connect_timeout=10) as conn:
            print("PostgreSQL connection successful!")

            # Check the existing tables.
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_schema = 'public'
                    ORDER BY table_name;
                    """
                )

                tables = cursor.fetchall()

                print("\nWAYGO database tables:")

                for table in tables:
                    print("-", table[0])

        return 0

    except psycopg.Error as error:
        print("PostgreSQL connection failed.")
        print("Error type:", type(error).__name__)
        print("Please check the database connection settings.")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
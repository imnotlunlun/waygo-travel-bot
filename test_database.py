"""Test the connection to the WAYGO PostgreSQL database."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# Load environment variables
load_dotenv(Path(__file__).resolve().parent / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not configured.")


# Connect to PostgreSQL
try:
    with psycopg.connect(DATABASE_URL, connect_timeout=10) as conn:
        print("PostgreSQL connection successful!")

        # Check the existing tables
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

except psycopg.Error as error:
    print("PostgreSQL connection failed.")
    print("Error type:", type(error).__name__)
    print("Please check the database connection settings.")
from backend.repositories.itinerary_repository import (
    get_database_connection,
)


def main():
    # Add an optional opening hours field to the POI table.
    with get_database_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                ALTER TABLE pois
                ADD COLUMN IF NOT EXISTS opening_hours TEXT;
            """)

    print("SUCCESS: pois.opening_hours field is ready.")


if __name__ == "__main__":
    main()
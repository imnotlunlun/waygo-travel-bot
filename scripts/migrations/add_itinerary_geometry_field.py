"""Add walking route geometry to itinerary items."""

from backend.repositories.itinerary_repository import (
    get_database_connection,
)


def main():
    with get_database_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                ALTER TABLE itinerary_items
                ADD COLUMN IF NOT EXISTS
                route_geometry JSONB;
            """)

        conn.commit()

    print("Itinerary geometry field added successfully.")


if __name__ == "__main__":
    main()
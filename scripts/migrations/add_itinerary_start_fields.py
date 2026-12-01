"""Add optional starting location fields to itineraries."""

from backend.repositories.itinerary_repository import (
    get_database_connection,
)


def main():
    with get_database_connection() as conn:
        with conn.cursor() as cursor:
            # Add optional starting location fields.
            cursor.execute(
                """
                ALTER TABLE itineraries
                    ADD COLUMN IF NOT EXISTS
                        start_latitude DOUBLE PRECISION,
                    ADD COLUMN IF NOT EXISTS
                        start_longitude DOUBLE PRECISION,
                    ADD COLUMN IF NOT EXISTS
                        start_name TEXT;
                """
            )

            # Ensure both coordinates are valid or both are null.
            cursor.execute(
                """
                ALTER TABLE itineraries
                DROP CONSTRAINT IF EXISTS
                    chk_itinerary_start_coordinates;
                """
            )

            cursor.execute(
                """
                ALTER TABLE itineraries
                ADD CONSTRAINT chk_itinerary_start_coordinates
                CHECK (
                    (
                        start_latitude IS NULL
                        AND start_longitude IS NULL
                    )
                    OR
                    (
                        start_latitude IS NOT NULL
                        AND start_longitude IS NOT NULL
                        AND start_latitude BETWEEN -90 AND 90
                        AND start_longitude BETWEEN -180 AND 180
                    )
                );
                """
            )

        conn.commit()

    print("Itinerary start location fields: OK")


if __name__ == "__main__":
    main()
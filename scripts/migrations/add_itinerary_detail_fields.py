"""Add detailed travel information fields to itinerary tables."""

from backend.repositories.itinerary_repository import (
    get_database_connection,
)


def main():
    with get_database_connection() as conn:
        with conn.cursor() as cursor:

            # Add itinerary-level summary fields.
            cursor.execute(
                """
                ALTER TABLE itineraries
                    ADD COLUMN IF NOT EXISTS
                        total_walking_distance_km DOUBLE PRECISION
                        CHECK (total_walking_distance_km >= 0),

                    ADD COLUMN IF NOT EXISTS
                        total_visit_minutes INTEGER
                        CHECK (total_visit_minutes >= 0),

                    ADD COLUMN IF NOT EXISTS
                        total_trip_minutes DOUBLE PRECISION
                        CHECK (total_trip_minutes >= 0);
                """
            )

            # Add POI-level visit and walking segment fields.
            cursor.execute(
                """
                ALTER TABLE itinerary_items
                    ADD COLUMN IF NOT EXISTS
                        visit_duration_minutes INTEGER
                        CHECK (visit_duration_minutes >= 0),

                    ADD COLUMN IF NOT EXISTS
                        distance_from_previous_km DOUBLE PRECISION
                        CHECK (distance_from_previous_km >= 0),

                    ADD COLUMN IF NOT EXISTS
                        walking_minutes_from_previous DOUBLE PRECISION
                        CHECK (walking_minutes_from_previous >= 0);
                """
            )

        # Commit both schema changes together.
        conn.commit()

    print("Itinerary summary fields: OK")
    print("Itinerary item detail fields: OK")
    print("Database migration completed successfully.")


if __name__ == "__main__":
    main()
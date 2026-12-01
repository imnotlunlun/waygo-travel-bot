"""Add pending trip context to conversation states."""

from backend.repositories.itinerary_repository import (
    get_database_connection,
)


def main():
    with get_database_connection() as conn:
        with conn.cursor() as cursor:
            # Add an optional trip reference for pending actions.
            cursor.execute(
                """
                ALTER TABLE user_conversation_states
                ADD COLUMN IF NOT EXISTS pending_trip_id BIGINT
                REFERENCES trips(id) ON DELETE SET NULL;
                """
            )

        conn.commit()

    print("Conversation pending trip field: OK")


if __name__ == "__main__":
    main()
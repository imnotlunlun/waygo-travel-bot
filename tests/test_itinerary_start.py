"""Test optional itinerary starting locations."""

from unittest.mock import patch, MagicMock

from backend.repositories.itinerary_repository import (
    save_optimized_itinerary,
    get_current_itinerary,
)


def main():
    # Prepare test locations.
    start = {
        "id": None,
        "name": "Test Start",
        "latitude": 25.1831,
        "longitude": 121.4108,
    }

    poi = {
        "id": 1,
        "name": "Test POI",
        "latitude": 25.1850,
        "longitude": 121.4120,
    }

    # Mock database operations to avoid modifying real trips.
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value

    cursor.fetchone.side_effect = [
        (1,),
        (0,),
        (100,),
    ]

    with patch(
        "backend.repositories.itinerary_repository.get_database_connection"
    ) as mock_connection:

        mock_connection.return_value.__enter__.return_value = conn

        itinerary_id = save_optimized_itinerary(
            trip_id=1,
            ordered_locations=[start, poi],
            total_walking_minutes=10.0,
        )

        assert itinerary_id == 100

        # Verify that the external start is saved separately.
        calls = cursor.execute.call_args_list

        itinerary_insert = next(
            call for call in calls
            if "INSERT INTO itineraries" in call.args[0]
        )

        assert itinerary_insert.args[1][-3:] == (
            25.1831,
            121.4108,
            "Test Start",
        )

        item_inserts = [
            call for call in calls
            if "INSERT INTO itinerary_items" in call.args[0]
        ]

        assert len(item_inserts) == 1
        assert item_inserts[0].args[1] == (100, 1, 1)

        print("External start save: PASS")

        # Simulate reading a saved itinerary.
        cursor.fetchall.return_value = [
            (
                100, 1, 10.0, 1, 1,
                "Test POI", 25.1850, 121.4120,
                25.1831, 121.4108, "Test Start",
            )
        ]

        result = get_current_itinerary(1)
        locations = result["ordered_locations"]

        assert len(locations) == 2
        assert locations[0]["id"] is None
        assert locations[0]["stop_order"] == 0
        assert locations[0]["latitude"] == 25.1831
        assert locations[0]["longitude"] == 121.4108
        assert locations[1]["id"] == 1
        assert locations[1]["stop_order"] == 1

        print("External start read: PASS")

        # Verify backward compatibility without an external start.
        cursor.fetchall.return_value = [
            (
                100, 1, 10.0, 1, 1,
                "Test POI", 25.1850, 121.4120,
                None, None, None,
            )
        ]

        result = get_current_itinerary(1)

        assert len(result["ordered_locations"]) == 1
        assert result["ordered_locations"][0]["stop_order"] == 1

        print("Flexible itinerary read: PASS")

    print("All itinerary start tests passed.")


if __name__ == "__main__":
    main()
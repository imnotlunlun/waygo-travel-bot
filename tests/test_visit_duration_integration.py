"""Test visit duration integration in itinerary planning."""

from unittest.mock import patch

from backend.services.itinerary_planning_service import (
    plan_trip_walking_route,
)


def main():
    selected_pois = [
        {
            "id": 1,
            "name": "Cafe",
            "latitude": 25.16,
            "longitude": 121.44,
            "category": "cafe",
        },
        {
            "id": 2,
            "name": "Park",
            "latitude": 25.17,
            "longitude": 121.45,
            "category": "park",
        },
        {
            "id": 3,
            "name": "Museum",
            "latitude": 25.18,
            "longitude": 121.46,
            "category": "museum",
        },
    ]

    start_location = {
        "id": None,
        "name": "External Start",
        "latitude": 25.15,
        "longitude": 121.43,
    }

    def mock_walking_matrices(locations):
        """Generate mock distance and time matrices."""

        time_matrix = {
            i: {
                j: 0.0 if i == j else 10.0
                for j in range(len(locations))
            }
            for i in range(len(locations))
        }

        distance_matrix = {
            i: {
                j: minutes * 3.5 / 60
                for j, minutes in row.items()
            }
            for i, row in time_matrix.items()
        }

        return {
            "distance_matrix": distance_matrix,
            "time_matrix": time_matrix,
        }

    with patch(
        "backend.services.itinerary_planning_service.get_trip_pois",
        return_value=selected_pois,
    ), patch(
        "backend.services.itinerary_planning_service.build_walking_matrices",
        side_effect=mock_walking_matrices,
    ):
        for mode, start in [
            ("Flexible", None),
            ("Fixed", start_location),
        ]:
            result = plan_trip_walking_route(
                user_id=1,
                trip_id=1,
                start_location=start,
            )

            assert result["status"] == "success"

            durations = {
                location["id"]: location["visit_duration_minutes"]
                for location in result["ordered_locations"]
            }

            assert durations[1] == 60
            assert durations[2] == 45
            assert durations[3] == 90
            assert result["total_visit_minutes"] == 195

            expected_walking = 20.0 if start is None else 30.0

            assert result["total_walking_minutes"] == expected_walking
            assert result["total_trip_minutes"] == 195 + expected_walking

            if start is not None:
                assert durations[None] == 0

            print(f"{mode} mode: PASS")
            print(f"Walking: {result['total_walking_minutes']}")
            print(f"Visit: {result['total_visit_minutes']}")
            print(f"Total: {result['total_trip_minutes']}")
            print()

    print("All visit duration integration tests passed.")


if __name__ == "__main__":
    main()
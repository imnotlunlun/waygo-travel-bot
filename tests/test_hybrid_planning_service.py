"""Verify hybrid optimization through the planning service."""

from unittest.mock import patch

from backend.services.itinerary_planning_service import (
    plan_trip_walking_route,
)


def mock_time_matrix(locations):
    """Generate a deterministic walking time matrix."""

    n = len(locations)

    return {
        i: {
            j: 0 if i == j else abs(i - j) + 1
            for j in range(n)
        }
        for i in range(n)
    }

def mock_walking_matrices(locations):
    """Build mock distance and time matrices for integration tests."""

    time_matrix = mock_time_matrix(locations)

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
def main():

    for poi_count in (9, 10, 15, 16):

        selected_pois = [
            {
                "id": i + 1,
                "name": f"POI {i + 1}",
                "latitude": 25.1678 + i * 0.001,
                "longitude": 121.4456,
            }
            for i in range(poi_count)
        ]

        for fixed_start in (False, True):

            start_location = (
                {
                    "id": None,
                    "name": "External Start",
                    "latitude": 25.1668,
                    "longitude": 121.4456,
                }
                if fixed_start
                else None
            )

            mode = "Fixed" if fixed_start else "Flexible"

            with patch(
                "backend.services.itinerary_planning_service.get_trip_pois",
                return_value=selected_pois,
            ), patch(
                "backend.services.itinerary_planning_service.build_walking_matrices",
                side_effect=mock_walking_matrices,
            ) as mock_matrix:

                result = plan_trip_walking_route(
                    user_id=1,
                    trip_id=1,
                    start_location=start_location,
                )

                # Reject excessive POI counts before routing.
                if poi_count > 15:
                    assert result["status"] == "too_many_pois"
                    assert mock_matrix.call_count == 0

                    print(
                        f"{poi_count} POIs | {mode} | "
                        "Rejected | PASS"
                    )
                    continue

                assert result["status"] == "success"

                expected_algorithm = (
                    "exact"
                    if poi_count <= 9
                    else "greedy_two_opt"
                )

                assert result["algorithm"] == expected_algorithm
                assert mock_matrix.call_count == 1

                ordered = result["ordered_locations"]

                # Verify that all selected POIs are preserved.
                actual_ids = sorted(
                    p["id"]
                    for p in ordered
                    if p["id"] is not None
                )

                assert actual_ids == list(
                    range(1, poi_count + 1)
                )

                assert len(ordered) == (
                    poi_count + int(fixed_start)
                )

                if fixed_start:
                    assert ordered[0]["id"] is None

                print(
                    f"{poi_count} POIs | {mode} | "
                    f"{result['algorithm']} | PASS"
                )

    print("\nAll hybrid planning service tests passed.")


if __name__ == "__main__":
    main()
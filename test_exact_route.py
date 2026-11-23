
"""Test exact walking route optimization with PostgreSQL POIs."""

from trip_poi_repository import get_trip_pois
from route_matrix import build_walking_time_matrix
from route_optimizer_exact import optimize_route_exact


USER_ID = 1
TRIP_ID = 2

# Temporary starting point: Tamsui MRT Station.
start = {
    "name": "淡水捷運站",
    "latitude": 25.1677,
    "longitude": 121.4457,
}

# Get selected POIs from PostgreSQL.
pois = get_trip_pois(USER_ID, TRIP_ID)

if pois is None:
    print("Trip not found or access denied.")

elif not pois:
    print("No selected POIs in this trip.")

else:
    locations = [start] + pois

    print(f"Selected POIs: {len(pois)}")
    print("Building walking time matrix...")

    # Request walking times from Valhalla.
    matrix = build_walking_time_matrix(locations)

    print("Optimizing route...")

    # Find the minimum-time visiting order.
    result = optimize_route_exact(locations, matrix)

    ordered_locations = result["ordered_locations"]

    print("\nWAYGO Exact Optimized Route")

    for index, location in enumerate(ordered_locations):
        print(f"{index}. {location['name']}")

    print("\nWalking time for each leg:")

    # Match locations to their original matrix indices.
    def find_location_index(target):
        for index, location in enumerate(locations):
            if location is target:
                return index

        raise ValueError("Location not found in matrix.")

    # Display walking time for each route segment.
    total_leg_minutes = 0.0

    for index in range(len(ordered_locations) - 1):
        current = ordered_locations[index]
        next_location = ordered_locations[index + 1]

        start_index = find_location_index(current)
        end_index = find_location_index(next_location)

        minutes = matrix[start_index][end_index]
        total_leg_minutes += minutes

        print(
            f"{index + 1}. "
            f"{current['name']} -> {next_location['name']}: "
            f"{minutes:.1f} min"
        )

    print(
        "\nTotal walking minutes:",
        result["total_walking_minutes"],
    )

    print(
        "Sum of route segments:",
        round(total_leg_minutes, 1),
        "minutes",
    )

    # Compare against the previous nearest-neighbor test.
    original_minutes = 118.4

    saved_minutes = round(
        original_minutes - result["total_walking_minutes"],
        1,
    )

    print("Previous walking minutes:", original_minutes)
    print("Time saved:", saved_minutes, "minutes")

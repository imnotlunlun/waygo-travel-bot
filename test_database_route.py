
"""Test walking route optimization using selected trip POIs."""

from trip_poi_repository import get_trip_pois
from route_optimizer import optimize_walking_route
from route_service import get_walking_route


# Existing test trip in PostgreSQL.
USER_ID = 1
TRIP_ID = 2

# Temporary starting point: Tamsui MRT Station.
start = {
    "name": "淡水捷運站",
    "latitude": 25.1677,
    "longitude": 121.4457,
}

pois = get_trip_pois(USER_ID, TRIP_ID)

if pois is None:
    print("Trip not found or access denied.")

elif not pois:
    print("No selected POIs in this trip.")

else:
    print(f"Selected POIs: {len(pois)}")

    result = optimize_walking_route(start, pois)

    print("\nWAYGO Optimized Walking Route")
    print("Start:", start["name"])

    current = start
    total_distance = 0.0

    for index, poi in enumerate(result["ordered_pois"], start=1):
        route = get_walking_route(
            current["latitude"],
            current["longitude"],
            poi["latitude"],
            poi["longitude"],
        )

        print(
            f"{index}. {current['name']} -> {poi['name']}: "
            f"{route['duration_minutes']} min, "
            f"{route['distance_km']} km"
        )

        total_distance += route["distance_km"]
        current = poi

    print(
        "\nTotal walking minutes:",
        result["total_walking_minutes"],
    )

    print(
        "Total walking distance:",
        round(total_distance, 2),
        "km",
    )

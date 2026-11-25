
"""Test WAYGO itinerary planning with saved PostgreSQL POIs."""

import requests

from backend.services.itinerary_planning_service import plan_trip_walking_route


USER_ID = 1
TRIP_ID = 2

START_LOCATION = {
    "name": "淡水捷運站",
    "latitude": 25.1677,
    "longitude": 121.4457,
}


def main():
    """Plan and display the optimized walking itinerary."""

    print("WAYGO Itinerary Planning Test")
    print("User ID:", USER_ID)
    print("Trip ID:", TRIP_ID)
    print("Starting point:", START_LOCATION["name"])

    result = plan_trip_walking_route(
        USER_ID,
        TRIP_ID,
        START_LOCATION,
    )

    print("\nPlanning status:", result["status"])

    if result["status"] != "success":
        print("Message:", result["message"])
        return

    print("\nOptimized itinerary:")

    for index, location in enumerate(
        result["ordered_locations"]
    ):
        print(f"{index}. {location['name']}")

    print(
        "\nTotal walking minutes:",
        result["total_walking_minutes"],
    )

    print("Time source:", result["time_source"])


if __name__ == "__main__":
    try:
        main()

    except requests.RequestException as error:
        print("Routing service request failed.")
        print("Error type:", type(error).__name__)

        if error.response is not None:
            print("HTTP status:", error.response.status_code)

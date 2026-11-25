"""Inspect selected POIs for a WAYGO trip."""

from backend.repositories.trip_poi_repository import get_trip_pois


def main():
    """Display selected POIs for a specified trip."""

    user_id = input("Enter user ID: ").strip()
    trip_id = input("Enter trip ID: ").strip()

    pois = get_trip_pois(user_id, trip_id)

    if pois is None:
        print("Trip not found or access denied.")

    elif not pois:
        print("No POIs selected for this trip.")

    else:
        print(f"Selected POIs: {len(pois)}")

        for poi in pois:
            print(
                poi["name"],
                poi["latitude"],
                poi["longitude"],
            )


if __name__ == "__main__":
    main()
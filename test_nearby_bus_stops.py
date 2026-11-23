
"""Find candidate bus stops near selected WAYGO attractions."""

import math


BUS_STOPS = [
    {
        "name": "情人橋",
        "lat": 25.18443,
        "lon": 121.4114168,
    },
    {
        "name": "漁人碼頭",
        "lat": 25.18304,
        "lon": 121.41446,
    },
    {
        "name": "紅毛城(真理大學)",
        "lat": 25.17413801,
        "lon": 121.4343127,
    },
    {
        "name": "小白宮(淡水分局)",
        "lat": 25.173459,
        "lon": 121.435833,
    },
    {
        "name": "捷運淡水站",
        "lat": 25.168631,
        "lon": 121.445482,
    },
]


ATTRACTIONS = [
    {
        "name": "情人橋",
        "lat": 25.1831017,
        "lon": 121.4108054,
    },
    {
        "name": "小白宮",
        "lat": 25.1741213,
        "lon": 121.436234,
    },
]


def haversine_meters(lat1, lon1, lat2, lon2):
    """Calculate straight-line distance between two coordinates."""

    earth_radius = 6371000

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a),
    )

    return earth_radius * c


def find_nearby_stops(attraction, radius_meters=500):
    """Find candidate stops within a straight-line radius."""

    results = []

    for stop in BUS_STOPS:
        distance = haversine_meters(
            attraction["lat"],
            attraction["lon"],
            stop["lat"],
            stop["lon"],
        )

        if distance <= radius_meters:
            results.append(
                {
                    "name": stop["name"],
                    "distance_meters": round(distance),
                }
            )

    return sorted(
        results,
        key=lambda item: item["distance_meters"],
    )


def main():
    """Print nearby candidate stops for each attraction."""

    for attraction in ATTRACTIONS:
        print(f"\nAttraction: {attraction['name']}")

        nearby_stops = find_nearby_stops(attraction)

        if not nearby_stops:
            print("No nearby stops found.")
            continue

        for stop in nearby_stops:
            print(
                f"- {stop['name']}: "
                f"{stop['distance_meters']} meters"
            )


if __name__ == "__main__":
    main()

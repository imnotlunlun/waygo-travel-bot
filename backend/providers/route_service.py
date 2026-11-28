"""Fetch pedestrian routes from the Valhalla routing service."""

import requests


VALHALLA_URL = "https://valhalla1.openstreetmap.de/route"


def get_walking_route(start_lat, start_lon, end_lat, end_lon):
    """Return walking distance, duration and geometry between two coordinates."""

    payload = {
        "locations": [
            {"lat": start_lat, "lon": start_lon},
            {"lat": end_lat, "lon": end_lon},
        ],
        "costing": "pedestrian",
        "units": "kilometers",
    }

    response = requests.get(
        VALHALLA_URL,
        json=payload,
        timeout=30,
    )

    if not response.ok:
        print("Valhalla HTTP status:", response.status_code)
        print("Valhalla error details:", response.text)
        response.raise_for_status()

    data = response.json()
    trip = data["trip"]
    summary = trip["summary"]

    # Extract encoded route geometry from each leg.
    encoded_shapes = [
        leg["shape"]
        for leg in trip["legs"]
    ]

    return {
        "distance_km": summary["length"],
        "duration_minutes": round(summary["time"] / 60, 1),
        "encoded_shapes": encoded_shapes,
    }


def get_multi_stop_walking_route(ordered_locations):
    """Fetch walking geometry for an ordered list of locations."""

    if len(ordered_locations) < 2:
        raise ValueError("At least two locations are required.")

    payload = {
        "locations": [
            {
                "lat": float(location["latitude"]),
                "lon": float(location["longitude"]),
                "type": "break",
            }
            for location in ordered_locations
        ],
        "costing": "pedestrian",
        "units": "kilometers",
        "shape_format": "polyline6",
    }

    response = requests.get(
        VALHALLA_URL,
        json=payload,
        timeout=30,
    )

    if not response.ok:
        print("Valhalla HTTP status:", response.status_code)
        print("Valhalla error details:", response.text)
        response.raise_for_status()

    trip = response.json()["trip"]
    summary = trip["summary"]
    legs = trip["legs"]

    # Validate that every consecutive pair has a route leg.
    if len(legs) != len(ordered_locations) - 1:
        raise ValueError("Unexpected number of route legs.")

    return {
        "distance_km": summary["length"],
        "duration_minutes": round(summary["time"] / 60, 1),
        "encoded_shapes": [
            leg["shape"] for leg in legs
        ],
    }


"""Fetch pedestrian routes from the Valhalla routing service."""

import requests


VALHALLA_URL = "https://valhalla1.openstreetmap.de/route"


def get_walking_route(start_lat, start_lon, end_lat, end_lon):
    """Return walking distance and duration between two coordinates."""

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
    summary = data["trip"]["summary"]

    return {
        "distance_km": summary["length"],
        "duration_minutes": round(summary["time"] / 60, 1),
    }


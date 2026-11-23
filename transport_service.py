
"""Represent verified transport options for WAYGO."""

from walking_time import estimate_walking_minutes


def build_walking_option(distance_km):
    """Build a walking option from a routed distance."""

    if distance_km < 0:
        raise ValueError("Distance cannot be negative.")

    return {
        "mode": "walking",
        "duration_minutes": estimate_walking_minutes(distance_km),
        "distance_km": distance_km,
        "source": "valhalla_distance",
        "available": True,
    }


def build_transit_option(
    duration_minutes,
    source,
):
    """Build a transit option from verified travel-time data."""

    if duration_minutes is None:
        return {
            "mode": "transit",
            "duration_minutes": None,
            "distance_km": None,
            "source": source,
            "available": False,
        }

    if duration_minutes < 0:
        raise ValueError("Duration cannot be negative.")

    return {
        "mode": "transit",
        "duration_minutes": duration_minutes,
        "distance_km": None,
        "source": source,
        "available": True,
    }


def choose_fastest_transport(options):
    """Select the fastest available transport option."""

    available_options = [
        option
        for option in options
        if option["available"]
        and option["duration_minutes"] is not None
    ]

    if not available_options:
        return None

    return min(
        available_options,
        key=lambda option: option["duration_minutes"],
    )

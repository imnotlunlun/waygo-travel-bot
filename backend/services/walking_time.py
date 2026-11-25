
"""Estimate sightseeing walking time from routed distance."""

DEFAULT_WALKING_SPEED_KMH = 3.5


def estimate_walking_minutes(
    distance_km,
    speed_kmh=DEFAULT_WALKING_SPEED_KMH,
):
    """Estimate walking minutes using a configurable walking speed."""

    if distance_km < 0:
        raise ValueError("Distance cannot be negative.")

    if speed_kmh <= 0:
        raise ValueError("Walking speed must be greater than zero.")

    minutes = distance_km / speed_kmh * 60

    return round(minutes, 1)

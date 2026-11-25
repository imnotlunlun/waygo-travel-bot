
"""Optimize walking routes between selected POIs."""

from backend.providers.route_service import get_walking_route


def optimize_walking_route(start, pois):
    """Order POIs using a nearest-travel-time heuristic."""

    remaining = pois.copy()
    ordered = []
    current = start
    total_minutes = 0.0

    while remaining:
        candidates = []

        for poi in remaining:
            route = get_walking_route(
                current["latitude"],
                current["longitude"],
                poi["latitude"],
                poi["longitude"],
            )

            candidates.append((route["duration_minutes"], poi))

        best_minutes, best_poi = min(
            candidates,
            key=lambda item: item[0],
        )

        ordered.append(best_poi)
        total_minutes += best_minutes
        current = best_poi
        remaining.remove(best_poi)

    return {
        "ordered_pois": ordered,
        "total_walking_minutes": round(total_minutes, 1),
    }

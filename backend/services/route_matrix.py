
"""Build a walking travel-time matrix for WAYGO."""

from backend.providers.route_service import get_walking_route
from backend.services.walking_time import estimate_walking_minutes

def build_walking_time_matrix(locations):
    """Calculate walking times between all ordered location pairs."""

    if not locations:
        raise ValueError("At least one location is required.")

    matrix = {}
    route_cache = {}

    for start_index, start in enumerate(locations):
        matrix[start_index] = {}

        for end_index, end in enumerate(locations):
            if start_index == end_index:
                matrix[start_index][end_index] = 0.0
                continue

            cache_key = (start_index, end_index)

            if cache_key not in route_cache:
                route = get_walking_route(
                    start["latitude"],
                    start["longitude"],
                    end["latitude"],
                    end["longitude"],
                )

                route_cache[cache_key] = estimate_walking_minutes(
                route["distance_km"]
                )

            matrix[start_index][end_index] = route_cache[cache_key]

    return matrix

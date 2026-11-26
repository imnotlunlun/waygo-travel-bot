
"""Find the shortest walking itinerary using exhaustive search."""

from itertools import permutations


def optimize_route_exact(locations, time_matrix, fixed_start=True):
    """Find the minimum-time route with an optional fixed start."""

    if not locations:
        raise ValueError("At least one location is required.")

    # Determine which locations can be reordered.
    if fixed_start:
        poi_indices = range(1, len(locations))
    else:
        poi_indices = range(len(locations))

    best_order = None
    best_minutes = float("inf")

    for order in permutations(poi_indices):
        if fixed_start:
            route_indices = (0,) + order
        else:
            route_indices = order

        total_minutes = sum(
            time_matrix[route_indices[i]][route_indices[i + 1]]
            for i in range(len(route_indices) - 1)
        )

        if total_minutes < best_minutes:
            best_minutes = total_minutes
            best_order = route_indices

    if best_order is None:
        best_order = (0,)
        best_minutes = 0.0

    return {
        "ordered_locations": [
            locations[index] for index in best_order
        ],
        "total_walking_minutes": round(best_minutes, 1),
    }

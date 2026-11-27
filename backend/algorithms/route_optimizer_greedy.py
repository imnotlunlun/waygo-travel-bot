"""Optimize walking routes using a matrix-based greedy heuristic."""

from math import isfinite


def optimize_route_greedy(locations, time_matrix, fixed_start=True):
    """Find a low-cost walking route using nearest-neighbor search."""

    if not locations:
        raise ValueError("At least one location is required.")

    location_count = len(locations)

    # Select candidate starting points.
    if fixed_start:
        start_indices = [0]
    else:
        start_indices = range(location_count)

    best_order = None
    best_minutes = float("inf")

    # Evaluate a greedy route from each allowed starting point.
    for start_index in start_indices:
        remaining = set(range(location_count))
        remaining.remove(start_index)

        route_order = [start_index]
        current = start_index
        total_minutes = 0.0

        while remaining:
            # Select the nearest reachable unvisited location.
            next_index = min(
                remaining,
                key=lambda index: (
                    time_matrix[current][index],
                    index,
                ),
            )

            travel_minutes = time_matrix[current][next_index]

            if not isfinite(travel_minutes) or travel_minutes < 0:
                break

            route_order.append(next_index)
            total_minutes += travel_minutes

            remaining.remove(next_index)
            current = next_index

        # Reject incomplete routes.
        if remaining:
            continue

        # Retain the best complete greedy route.
        if total_minutes < best_minutes:
            best_minutes = total_minutes
            best_order = route_order

    if best_order is None:
        raise ValueError("No complete greedy walking route found.")

    return {
        "ordered_locations": [
            locations[index] for index in best_order
        ],
        "total_walking_minutes": round(best_minutes, 1),
    }
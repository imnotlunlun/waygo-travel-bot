"""Combine greedy search and 2-opt for walking route optimization."""

from backend.algorithms.route_optimizer_greedy import (
    optimize_route_greedy,
)
from backend.algorithms.route_optimizer_two_opt import (
    improve_route_two_opt,
)


def optimize_route_heuristic(
    locations,
    time_matrix,
    fixed_start=True,
):
    """Generate and improve a complete walking route."""

    # Generate an initial greedy route.
    greedy_result = optimize_route_greedy(
        locations,
        time_matrix,
        fixed_start=fixed_start,
    )

    # Map location objects back to matrix indices.
    index_map = {
        id(location): index
        for index, location in enumerate(locations)
    }

    initial_order = [
        index_map[id(location)]
        for location in greedy_result["ordered_locations"]
    ]

    # Improve the initial route using 2-opt.
    improved_result = improve_route_two_opt(
        initial_order,
        time_matrix,
        fixed_start=fixed_start,
    )

    # Return the same result structure as exact search.
    return {
        "ordered_locations": [
            locations[index]
            for index in improved_result["route_order"]
        ],
        "total_walking_minutes": round(
            improved_result["total_walking_minutes"], 1
        ),
    }
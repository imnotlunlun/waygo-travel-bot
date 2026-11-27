"""Improve walking routes using the 2-opt heuristic."""

from math import isfinite


def calculate_route_cost(route_order, time_matrix):
    """Calculate the total travel time of an open route."""

    total_minutes = 0.0

    for i in range(len(route_order) - 1):
        minutes = time_matrix[
            route_order[i]
        ][
            route_order[i + 1]
        ]

        if not isfinite(minutes) or minutes < 0:
            return float("inf")

        total_minutes += minutes

    return total_minutes


def improve_route_two_opt(
    route_order,
    time_matrix,
    fixed_start=True,
):
    """Improve an existing route by reversing route segments."""

    best_order = list(route_order)
    best_cost = calculate_route_cost(
        best_order, time_matrix
    )

    if not isfinite(best_cost):
        raise ValueError("Initial route is not feasible.")

    # Preserve the first location in fixed-start mode.
    first_index = 1 if fixed_start else 0

    improved = True

    while improved:
        improved = False

        for i in range(first_index, len(best_order) - 1):
            for j in range(i + 1, len(best_order)):

                # Reverse the selected route segment.
                candidate = (
                    best_order[:i]
                    + best_order[i:j + 1][::-1]
                    + best_order[j + 1:]
                )

                # Recalculate the full cost for asymmetric matrices.
                candidate_cost = calculate_route_cost(
                    candidate, time_matrix
                )

                if candidate_cost < best_cost - 1e-9:
                    best_order = candidate
                    best_cost = candidate_cost
                    improved = True

    return {
        "route_order": best_order,
        "total_walking_minutes": best_cost,
    }
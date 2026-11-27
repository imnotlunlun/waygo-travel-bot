"""Verify route improvement using the 2-opt heuristic."""

from backend.algorithms.route_optimizer_greedy import optimize_route_greedy
from backend.algorithms.route_optimizer_two_opt import improve_route_two_opt


def main():
    locations = [
        {"id": 0, "name": "A"},
        {"id": 1, "name": "B"},
        {"id": 2, "name": "C"},
        {"id": 3, "name": "D"},
    ]

    # Use an asymmetric synthetic time matrix.
    time_matrix = [
        [0, 2, 4, 10],
        [2, 0, 3, 4],
        [4, 3, 0, 20],
        [10, 4, 18, 0],
    ]

    # Generate the initial greedy route.
    greedy = optimize_route_greedy(
        locations,
        time_matrix,
        fixed_start=True,
    )

    initial_order = [
        p["id"] for p in greedy["ordered_locations"]
    ]

    # Improve the greedy route.
    improved = improve_route_two_opt(
        initial_order,
        time_matrix,
        fixed_start=True,
    )

    improved_order = improved["route_order"]

    print(
        "Greedy:",
        " -> ".join(
            locations[i]["name"] for i in initial_order
        ),
    )
    print("Before:", greedy["total_walking_minutes"])

    print(
        "2-opt:",
        " -> ".join(
            locations[i]["name"] for i in improved_order
        ),
    )
    print("After:", improved["total_walking_minutes"])

    # Verify route completeness and fixed-start constraint.
    assert sorted(improved_order) == [0, 1, 2, 3]
    assert improved_order[0] == 0

    # Verify that the route has improved.
    assert (
        improved["total_walking_minutes"]
        < greedy["total_walking_minutes"]
    )

    print("All 2-opt tests passed.")


if __name__ == "__main__":
    main()

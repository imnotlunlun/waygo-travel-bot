"""Compare exact and greedy route optimization."""

from backend.algorithms.route_optimizer_exact import optimize_route_exact
from backend.algorithms.route_optimizer_greedy import optimize_route_greedy


def main():
    locations = [
        {"id": 1, "name": "A"},
        {"id": 2, "name": "B"},
        {"id": 3, "name": "C"},
        {"id": 4, "name": "D"},
    ]

    # Use the same synthetic walking time matrix.
    time_matrix = [
        [0, 5, 10, 15],
        [5, 0, 8, 12],
        [10, 8, 0, 6],
        [15, 12, 6, 0],
    ]

    for fixed_start in (True, False):
        mode = "Fixed start" if fixed_start else "Flexible start"

        exact = optimize_route_exact(
            locations, time_matrix, fixed_start=fixed_start
        )

        greedy = optimize_route_greedy(
            locations, time_matrix, fixed_start=fixed_start
        )

        print(f"\nMode: {mode}")

        for name, result in (
            ("Exact", exact),
            ("Greedy", greedy),
        ):
            ordered = result["ordered_locations"]
            route = " -> ".join(p["name"] for p in ordered)

            print(f"{name}: {route}")
            print(f"Walking minutes: {result['total_walking_minutes']}")

            # Verify that every location appears exactly once.
            assert sorted(p["id"] for p in ordered) == [1, 2, 3, 4]

            # Verify the fixed-start constraint.
            if fixed_start:
                assert ordered[0]["id"] == 1

        # Exact search must not be worse than greedy search.
        assert (
            exact["total_walking_minutes"]
            <= greedy["total_walking_minutes"]
        )

        print("PASS")

    print("\nAll greedy route tests passed.")


if __name__ == "__main__":
    main()
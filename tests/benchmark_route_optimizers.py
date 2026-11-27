"""Benchmark walking route optimization algorithms."""

import random
from time import perf_counter

from backend.algorithms.route_optimizer_exact import (
    optimize_route_exact,
)
from backend.algorithms.route_optimizer_greedy import (
    optimize_route_greedy,
)
from backend.algorithms.route_optimizer_heuristic import (
    optimize_route_heuristic,
)


def build_test_data(n):
    """Generate a reproducible asymmetric time matrix."""

    rng = random.Random(42 + n)

    locations = [
        {"id": i, "name": f"POI {i + 1}"}
        for i in range(n)
    ]

    time_matrix = [
        [
            0 if i == j else rng.randint(3, 40)
            for j in range(n)
        ]
        for i in range(n)
    ]

    return locations, time_matrix


def benchmark(optimizer, locations, time_matrix):
    """Measure execution time and validate route completeness."""

    start_time = perf_counter()

    result = optimizer(
        locations,
        time_matrix,
        fixed_start=False,
    )

    elapsed_ms = (perf_counter() - start_time) * 1000

    # Verify that every location appears exactly once.
    expected_ids = sorted(p["id"] for p in locations)
    actual_ids = sorted(
        p["id"] for p in result["ordered_locations"]
    )

    assert actual_ids == expected_ids

    return result["total_walking_minutes"], elapsed_ms


def main():

    for n in (5, 6, 7, 8, 9, 10, 12, 15):

        locations, time_matrix = build_test_data(n)

        print(f"\nPOIs: {n}")
        print("-" * 65)

        algorithms = []

        # Limit exhaustive search to manageable input sizes.
        if n <= 9:
            algorithms.append(
                ("Exact", optimize_route_exact)
            )

        algorithms.extend([
            ("Greedy", optimize_route_greedy),
            ("Greedy + 2-opt", optimize_route_heuristic),
        ])

        exact_cost = None

        for name, optimizer in algorithms:

            cost, elapsed_ms = benchmark(
                optimizer,
                locations,
                time_matrix,
            )

            if name == "Exact":
                exact_cost = cost

            gap = (
                f"{(cost - exact_cost) / exact_cost * 100:.2f}%"
                if exact_cost is not None
                else "N/A"
            )

            print(
                f"{name:<18}"
                f"Cost: {cost:>6.1f} min | "
                f"CPU: {elapsed_ms:>10.3f} ms | "
                f"Gap: {gap}"
            )

    print("\nAll benchmark tests completed.")


if __name__ == "__main__":
    main()
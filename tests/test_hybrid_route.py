"""Test hybrid optimizer selection and POI count boundaries."""

from backend.algorithms.route_optimizer_hybrid import (
    optimize_route_hybrid,
)


def main():

    for poi_count in (5, 9, 10, 15, 16):

        for fixed_start in (False, True):

            # Include an additional location for fixed-start mode.
            location_count = poi_count + int(fixed_start)

            locations = [
                {"id": i, "name": f"POI {i}"}
                for i in range(location_count)
            ]

            if fixed_start:
                locations[0] = {
                    "id": None,
                    "name": "External Start",
                }

            # Create a synthetic walking time matrix.
            time_matrix = [
                [
                    0 if i == j else abs(i - j) + 1
                    for j in range(location_count)
                ]
                for i in range(location_count)
            ]

            mode = "Fixed" if fixed_start else "Flexible"

            # Verify that excessive POI counts are rejected.
            if poi_count > 15:
                try:
                    optimize_route_hybrid(
                        locations,
                        time_matrix,
                        fixed_start=fixed_start,
                    )
                except ValueError:
                    print(
                        f"{poi_count} POIs | {mode} | Rejected | PASS"
                    )
                else:
                    raise AssertionError(
                        "POI limit was not enforced."
                    )

                continue

            result = optimize_route_hybrid(
                locations,
                time_matrix,
                fixed_start=fixed_start,
            )

            expected_algorithm = (
                "exact"
                if poi_count <= 9
                else "greedy_two_opt"
            )

            assert result["algorithm"] == expected_algorithm

            ordered = result["ordered_locations"]

            # Verify that all input locations are preserved.
            assert sorted(map(id, ordered)) == sorted(
                map(id, locations)
            )

            # Verify the fixed-start constraint.
            if fixed_start:
                assert ordered[0]["id"] is None

            print(
                f"{poi_count} POIs | {mode} | "
                f"{result['algorithm']} | PASS"
            )

    print("\nAll hybrid optimizer tests passed.")


if __name__ == "__main__":
    main()
    
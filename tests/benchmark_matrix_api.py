"""Benchmark Valhalla pedestrian matrix API scalability."""

from time import perf_counter

from backend.providers.matrix_service import (
    get_walking_distance_matrix,
)


def main():

    # Generate distinct test coordinates in the Tamsui area.
    locations = [
        {
            "latitude": 25.1678 + (i // 4) * 0.001,
            "longitude": 121.4456 - (i % 4) * 0.001,
        }
        for i in range(16)
    ]

    for n in (6, 10, 16):

        print(f"\nLocations: {n}")
        print(f"Matrix size: {n} x {n}")
        print(f"Previous API requests: {n * (n - 1)}")

        start_time = perf_counter()

        try:
            matrix = get_walking_distance_matrix(
                locations[:n]
            )

            elapsed = perf_counter() - start_time

            # Verify matrix completeness.
            assert len(matrix) == n
            assert all(
                len(row) == n
                for row in matrix.values()
            )

            print("Matrix API requests: 1")
            print(f"Elapsed time: {elapsed:.3f} seconds")
            print("Status: PASS")

        except Exception as error:
            print(f"Status: FAIL - {error}")
            break

    print("\nMatrix API benchmark finished.")


if __name__ == "__main__":
    main()
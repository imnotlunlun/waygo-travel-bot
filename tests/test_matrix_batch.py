"""Verify matrix batching and global index mapping."""

from unittest.mock import patch

from backend.providers.matrix_service import (
    get_walking_distance_matrix,
)


def mock_fetch_block(sources, targets):
    """Return unique asymmetric values for every location pair."""

    return {
        i: {
            j: source["lat"] * 100 + target["lat"]
            for j, target in enumerate(targets)
        }
        for i, source in enumerate(sources)
    }


def main():

    for n in (6, 10, 11, 15, 16):

        locations = [
            {
                "latitude": i,
                "longitude": 121.0,
            }
            for i in range(n)
        ]

        with patch(
            "backend.providers.matrix_service.fetch_matrix_block",
            side_effect=mock_fetch_block,
        ) as mock_api:

            matrix = get_walking_distance_matrix(locations)

            expected_calls = 1 if n <= 10 else 4

            # Verify the number of matrix block requests.
            assert mock_api.call_count == expected_calls

            # Verify that each request respects the API limit.
            for call in mock_api.call_args_list:
                sources, targets = call.args
                assert len(sources) * len(targets) <= 100

            # Verify every global matrix index.
            for i in range(n):
                for j in range(n):
                    assert matrix[i][j] == i * 100 + j

            print(
                f"{n} x {n} | "
                f"Requests: {mock_api.call_count} | "
                f"Index mapping: PASS"
            )

    print("All matrix batch tests passed.")


if __name__ == "__main__":
    main()
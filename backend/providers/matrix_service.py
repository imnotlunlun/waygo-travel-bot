"""Fetch pedestrian distance matrices from Valhalla."""

from math import isfinite

import requests


VALHALLA_MATRIX_URL = (
    "https://valhalla1.openstreetmap.de/sources_to_targets"
)

MAX_MATRIX_PAIRS = 100
BATCH_SIZE = 8


def fetch_matrix_block(sources, targets):
    """Fetch and validate one directed distance matrix block."""

    payload = {
        "sources": sources,
        "targets": targets,
        "costing": "pedestrian",
        "units": "kilometers",
    }

    response = requests.get(
        VALHALLA_MATRIX_URL,
        json=payload,
        timeout=30,
    )

    response.raise_for_status()

    data = response.json()

    if data.get("units") != "kilometers":
        raise ValueError("Unexpected matrix distance units.")

    rows = data["sources_to_targets"]

    if len(rows) != len(sources):
        raise ValueError("Invalid matrix row count.")

    matrix = {}

    for i, row in enumerate(rows):

        if len(row) != len(targets):
            raise ValueError("Invalid matrix column count.")

        matrix[i] = {}

        for j, cell in enumerate(row):

            if (
                cell.get("from_index") != i
                or cell.get("to_index") != j
            ):
                raise ValueError("Invalid matrix indices.")

            distance = cell.get("distance")

            if (
                distance is None
                or not isinstance(distance, (int, float))
                or not isfinite(distance)
                or distance < 0
            ):
                raise ValueError(
                    f"Walking route unavailable: {i} -> {j}"
                )

            matrix[i][j] = float(distance)

    return matrix


def get_walking_distance_matrix(locations):
    """Build a complete distance matrix using bounded requests."""

    if not locations:
        raise ValueError("At least one location is required.")

    coordinates = [
        {
            "lat": float(location["latitude"]),
            "lon": float(location["longitude"]),
        }
        for location in locations
    ]

    location_count = len(coordinates)

    # Use one request when the matrix fits the API limit.
    if location_count ** 2 <= MAX_MATRIX_PAIRS:
        return fetch_matrix_block(
            coordinates,
            coordinates,
        )

    # Initialize the complete directed matrix.
    matrix = {
        i: {}
        for i in range(location_count)
    }

    # Split large matrices into smaller blocks.
    for source_offset in range(
        0, location_count, BATCH_SIZE
    ):

        sources = coordinates[
            source_offset:source_offset + BATCH_SIZE
        ]

        for target_offset in range(
            0, location_count, BATCH_SIZE
        ):

            targets = coordinates[
                target_offset:target_offset + BATCH_SIZE
            ]

            block = fetch_matrix_block(
                sources,
                targets,
            )

            # Convert local block indices to global indices.
            for i, row in block.items():
                for j, distance in row.items():

                    global_i = source_offset + i
                    global_j = target_offset + j

                    matrix[global_i][global_j] = distance

    # Verify the merged matrix is complete.
    if any(
        len(row) != location_count
        for row in matrix.values()
    ):
        raise ValueError("Incomplete merged distance matrix.")

    return matrix
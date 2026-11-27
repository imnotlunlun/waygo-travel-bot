"""Build walking distance and travel-time matrices for WAYGO."""

from backend.providers.matrix_service import get_walking_distance_matrix
from backend.services.walking_time import estimate_walking_minutes


def build_walking_matrices(locations):
    """Build distance and time matrices from routed distances."""

    if not locations:
        raise ValueError("At least one location is required.")

    # Fetch directed walking distances using the matrix provider.
    distance_matrix = get_walking_distance_matrix(locations)

    # Convert routed distances into sightseeing walking times.
    time_matrix = {
        i: {
            j: estimate_walking_minutes(distance)
            for j, distance in row.items()
        }
        for i, row in distance_matrix.items()
    }

    return {
        "distance_matrix": distance_matrix,
        "time_matrix": time_matrix,
    }


def build_walking_time_matrix(locations):
    """Preserve compatibility with existing route planning code."""

    return build_walking_matrices(locations)["time_matrix"]
"""Build a walking travel-time matrix for WAYGO."""

from backend.providers.matrix_service import get_walking_distance_matrix
from backend.services.walking_time import estimate_walking_minutes


def build_walking_time_matrix(locations):
    """Build a walking time matrix from routed distances."""

    if not locations:
        raise ValueError("At least one location is required.")

    # Fetch all directed walking distances in one API request.
    distance_matrix = get_walking_distance_matrix(locations)

    # Convert routed distances into sightseeing walking times.
    matrix = {
        i: {
            j: estimate_walking_minutes(distance)
            for j, distance in row.items()
        }
        for i, row in distance_matrix.items()
    }

    return matrix
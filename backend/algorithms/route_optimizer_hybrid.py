"""Select a walking route optimizer based on the POI count."""

from backend.algorithms.route_optimizer_exact import (
    optimize_route_exact,
)
from backend.algorithms.route_optimizer_heuristic import (
    optimize_route_heuristic,
)


EXACT_POI_LIMIT = 9
MAX_POIS = 15


def optimize_route_hybrid(
    locations,
    time_matrix,
    fixed_start=True,
):
    """Select exact or heuristic route optimization."""

    # Exclude the external start from the POI count.
    poi_count = len(locations) - int(fixed_start)

    if not 1 <= poi_count <= MAX_POIS:
        raise ValueError("Unsupported number of POIs.")

    # Select the optimizer based on the search space.
    if poi_count <= EXACT_POI_LIMIT:
        optimizer = optimize_route_exact
        algorithm = "exact"
    else:
        optimizer = optimize_route_heuristic
        algorithm = "greedy_two_opt"

    result = optimizer(
        locations,
        time_matrix,
        fixed_start=fixed_start,
    )

    result["algorithm"] = algorithm

    return result
"""Build decoded walking geometry for optimized itineraries."""

from backend.providers.route_service import (
    get_multi_stop_walking_route,
)
from backend.providers.polyline_decoder import decode_polyline


MAX_ROUTE_LOCATIONS = 10


def build_route_geometry(ordered_locations):
    """Build walking geometry using overlapping route batches."""

    if len(ordered_locations) < 2:
        return []

    segments = []

    # Use one overlapping location between consecutive batches.
    batch_step = MAX_ROUTE_LOCATIONS - 1

    for batch_start in range(
        0, len(ordered_locations) - 1, batch_step
    ):
        batch = ordered_locations[
            batch_start:batch_start + MAX_ROUTE_LOCATIONS
        ]

        route = get_multi_stop_walking_route(batch)

        for local_index, encoded_shape in enumerate(
            route["encoded_shapes"]
        ):
            coordinates = decode_polyline(encoded_shape)

            if len(coordinates) < 2:
                raise ValueError("Insufficient route geometry.")

            # Convert batch indices into global route indices.
            index = batch_start + local_index

            from_location = ordered_locations[index]
            to_location = ordered_locations[index + 1]

            segments.append({
                "from_stop_order": from_location.get(
                    "stop_order", index
                ),
                "to_stop_order": to_location.get(
                    "stop_order", index + 1
                ),
                "from_name": from_location["name"],
                "to_name": to_location["name"],
                "coordinates": coordinates,
            })

    # Ensure that no walking segment is missing.
    if len(segments) != len(ordered_locations) - 1:
        raise ValueError("Incomplete route geometry.")

    return segments

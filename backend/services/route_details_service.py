"""Calculate walking route details from existing matrices."""


def calculate_route_details(
    locations,
    ordered_locations,
    distance_matrix,
    time_matrix,
):
    """Assign walking distance and time to each optimized stop."""

    # Map each location object to its original matrix index.
    index_map = {
        id(location): index
        for index, location in enumerate(locations)
    }

    total_distance = 0.0
    total_walking_minutes = 0.0

    for i, location in enumerate(ordered_locations):

        # The first location has no incoming walking segment.
        if i == 0:
            distance = 0.0
            walking_minutes = 0.0
        else:
            previous_location = ordered_locations[i - 1]

            from_index = index_map[id(previous_location)]
            to_index = index_map[id(location)]

            distance = distance_matrix[from_index][to_index]
            walking_minutes = time_matrix[from_index][to_index]

        location["distance_from_previous_km"] = distance
        location["walking_minutes_from_previous"] = walking_minutes

        total_distance += distance
        total_walking_minutes += walking_minutes

    return {
        "total_walking_distance_km": round(total_distance, 3),
        "total_walking_minutes": round(total_walking_minutes, 1),
    }
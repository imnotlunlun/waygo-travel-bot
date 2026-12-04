"""Plan a walking itinerary from a trip's selected POIs."""

from backend.repositories.trip_poi_repository import get_trip_pois
from backend.services.route_matrix import build_walking_matrices
from backend.services.route_details_service import calculate_route_details
from backend.services.route_geometry_service import build_route_geometry
from backend.algorithms.route_optimizer_hybrid import (
    MAX_POIS,
    optimize_route_hybrid,
)
from backend.services.visit_duration_service import (
    get_visit_duration,
    calculate_total_visit_minutes,
)


def plan_trip_walking_route(user_id, trip_id, start_location=None):
    """Optimize selected trip POIs with an optional starting location."""

    selected_pois = get_trip_pois(user_id, trip_id)

    if selected_pois is None:
        return {
            "status": "trip_not_found",
            "message": "找不到行程，或沒有存取權限。",
        }

    if not selected_pois:
        return {
            "status": "no_pois",
            "message": "行程尚未加入景點，請先為行程新增景點。",
        }

    if len(selected_pois) > MAX_POIS:
        return {
            "status": "too_many_pois",
            "message": (
                f"目前示範版最多支援 {MAX_POIS} 個景點，"
                "請先調整景點數量。"
            ),
        }

    locations = []

    # Add an optional fixed starting location.
    if start_location is not None:
        locations.append(
            {
                "id": start_location.get("id"),
                "name": start_location["name"],
                "latitude": float(start_location["latitude"]),
                "longitude": float(start_location["longitude"]),
            }
        )

    # Include all selected POIs without duplicating an existing start POI.
    for poi in selected_pois:
        if (
            start_location is not None
            and start_location.get("id") is not None
            and poi["id"] == start_location["id"]
        ):
            continue

        locations.append(
            {
                "id": poi["id"],
                "name": poi["name"],
                "latitude": float(poi["latitude"]),
                "longitude": float(poi["longitude"]),
                "category": poi.get("category"),
                "custom_visit_duration_minutes": poi.get(
                    "custom_visit_duration_minutes"
                ),
            }
        )

    # Build distance and time matrices from the same provider result.
    matrices = build_walking_matrices(locations)

    distance_matrix = matrices["distance_matrix"]
    time_matrix = matrices["time_matrix"]

    result = optimize_route_hybrid(
        locations,
        time_matrix,
        fixed_start=start_location is not None,
    )

    # Calculate walking details for the optimized route.
    route_details = calculate_route_details(
        locations,
        result["ordered_locations"],
        distance_matrix,
        time_matrix,
    )

    # Assign estimated visit durations to optimized locations.
    for location in result["ordered_locations"]:
        if location["id"] is None:
            location["visit_duration_minutes"] = 0
        else:
            custom_duration = location.get("custom_visit_duration_minutes")
            location["visit_duration_minutes"] = (
                custom_duration
                if custom_duration is not None
                else get_visit_duration(location.get("category"))
            )

    # Calculate total sightseeing and trip duration.
    total_visit_minutes = calculate_total_visit_minutes(
        result["ordered_locations"]
    )

    total_trip_minutes = round(
        result["total_walking_minutes"] + total_visit_minutes,
        1,
    )

    # Assign stop orders consistent with itinerary storage.
    ordered_locations = result["ordered_locations"]

    first_stop_order = (
        0 if ordered_locations[0]["id"] is None else 1
    )

    for index, location in enumerate(ordered_locations):
        location["stop_order"] = first_stop_order + index
        location["route_geometry"] = None

    # Fetch and decode actual walking route geometry.
    geometry_segments = build_route_geometry(
        ordered_locations
    )

    # Attach each incoming route segment to its destination.
    for index, segment in enumerate(geometry_segments):
        ordered_locations[index + 1]["route_geometry"] = (
            segment["coordinates"]
        )

    return {
        "status": "success",
        "trip_id": trip_id,
        "ordered_locations": result["ordered_locations"],
        "total_walking_distance_km": route_details["total_walking_distance_km"],
        "total_walking_minutes": result["total_walking_minutes"],
        "total_visit_minutes": total_visit_minutes,
        "total_trip_minutes": total_trip_minutes,
        "time_source": "Valhalla pedestrian estimate",
        "algorithm": result["algorithm"],
    }


"""Plan a walking itinerary from a trip's selected POIs."""

from backend.repositories.trip_poi_repository import get_trip_pois
from backend.services.route_matrix import build_walking_time_matrix
from backend.algorithms.route_optimizer_hybrid import (
    MAX_POIS,
    optimize_route_hybrid,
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
            }
        )

    time_matrix = build_walking_time_matrix(locations)

    result = optimize_route_hybrid(
        locations,
        time_matrix,
        fixed_start=start_location is not None,
    )

    return {
        "status": "success",
        "trip_id": trip_id,
        "ordered_locations": result["ordered_locations"],
        "total_walking_minutes": result["total_walking_minutes"],
        "time_source": "Valhalla pedestrian estimate",
        "algorithm": result["algorithm"],
    }

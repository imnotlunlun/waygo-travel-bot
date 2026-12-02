import os
import logging

from backend.services.itinerary_planning_service import plan_trip_walking_route
from backend.services.line_messaging_service import push_route_result
from backend.line_ui.route_result_message import build_route_result_message


logger = logging.getLogger(__name__)

def run_route_planning(line_user_id, user_id, trip_id, trip_name, start_location):
    """Plan a walking route in the background and push the result."""

    try:
        result = plan_trip_walking_route(
            user_id,
            trip_id,
            start_location,
        )

        if result["status"] != "success":
            message_text = (
                f"⚠️ {trip_name}\n\n"
                f"{result['message']}"
            )
        else:
             # Save the optimized route before notifying the user.
            from backend.repositories.itinerary_repository import save_optimized_itinerary

            save_optimized_itinerary(
                trip_id=trip_id,
                ordered_locations=result["ordered_locations"],
                total_walking_minutes=result["total_walking_minutes"],
                total_walking_distance_km=result["total_walking_distance_km"],
                total_visit_minutes=result["total_visit_minutes"],
                total_trip_minutes=result["total_trip_minutes"],
            )

            # Generate a temporary link to the saved itinerary map.
            from backend.services.map_link_service import generate_map_token

            map_token = generate_map_token(trip_id, user_id)
            public_base_url = os.environ["WAYGO_PUBLIC_BASE_URL"].rstrip("/")

            map_url = (
                f"{public_base_url}/map"
                f"?trip_id={trip_id}&token={map_token}"
            )

            # Build the route planning result message.
            message_text = build_route_result_message(
                result,
                trip_name,
                map_url,
            )     

    except Exception as error:
        logger.exception("Route planning failed: %s", error)

        message_text = (
            f"⚠️ {trip_name}\n\n"
            "路線規劃暫時失敗，請稍後再試。"
        )

    try:
        push_route_result(line_user_id, message_text)

    except Exception as error:
        logger.exception("LINE route push failed: %s", error)

"""Handle incoming LINE location messages."""

from threading import Thread

from linebot.v3.messaging import (
    TextMessage,
    FlexMessage,
    FlexContainer,
)

from backend.repositories.user_repository import get_or_create_user

from backend.repositories.conversation_repository import (
    get_conversation_state,
    set_conversation_state,
    get_pending_trip_id,
)

from backend.repositories.trip_repository import (
    get_active_trip,
    get_user_trip,
)

from backend.repositories.trip_poi_repository import get_trip_pois

from backend.line_ui.explore_flex import build_explore_category_flex

from backend.services.itinerary_planning_service import MAX_POIS
from backend.services.route_planning_task import run_route_planning
from backend.services.line_messaging_service import reply_to_line

def handle_location_message(event, boundary_service):
    """Handle a location voluntarily shared by the LINE user."""

    # Initialize reply variables.
    reply_message = None
    latitude = event.message.latitude
    longitude = event.message.longitude

    # Read the LINE user information.
    line_user_id = getattr(event.source, "user_id", None)
    trip_id = None
    trip_name = None

    # Resolve the trip context for location sharing.
    if line_user_id:
        user_id = get_or_create_user(line_user_id)
        state = get_conversation_state(user_id)

        if state == "awaiting_trip_location":
            active_trip = get_active_trip(user_id)

            if active_trip:
                trip_id = active_trip["id"]
                trip_name = active_trip["name"]

    # Validate the received coordinates.
    if (
        latitude is None
        or longitude is None
        or not (-90 <= latitude <= 90)
        or not (-180 <= longitude <= 180)
    ):
        reply_text = "⚠️ 無法辨識位置資訊，請重新分享位置。"

    elif line_user_id and state == "awaiting_route_start":
        # Retrieve the trip associated with the pending route.
        pending_trip_id = get_pending_trip_id(user_id)

        trip = (
            get_user_trip(user_id, pending_trip_id)
            if pending_trip_id is not None
            else None
        )

        if not trip:
            set_conversation_state(user_id, "idle")
            reply_text = "⚠️ 找不到對應行程，請重新選擇路線規劃方式。"

        else:
            selected_pois = get_trip_pois(user_id, pending_trip_id)

            if selected_pois is None or len(selected_pois) < 2:
                set_conversation_state(user_id, "idle")
                reply_text = "請先新增至少 2 個景點。"

            elif len(selected_pois) > MAX_POIS:
                set_conversation_state(user_id, "idle")
                reply_text = (
                    f"目前最多支援 {MAX_POIS} 個景點，"
                    "請先調整景點數量。"
                )

            else:
                # Create a coordinate-based starting location.
                start_location = {
                    "id": None,
                    "name": "指定出發位置",
                    "latitude": float(latitude),
                    "longitude": float(longitude),
                }

                # Clear the pending location state.
                set_conversation_state(user_id, "idle")

                # Start fixed-start route optimization.
                Thread(
                    target=run_route_planning,
                    args=(
                        line_user_id,
                        user_id,
                        pending_trip_id,
                        trip["name"],
                        start_location,
                    ),
                    daemon=True,
                ).start()

                reply_text = (
                    "🗺️ WAYGO 正在規劃路線！\n\n"
                    f"📋 {trip['name']}\n"
                    f"📍 已選景點：{len(selected_pois)} 個\n"
                    "🚶 規劃模式：指定出發位置\n\n"
                    "系統將從您指定的位置開始，"
                    "安排最佳步行路線。\n\n"
                    "完成後會傳送 LINE 訊息。"
                )

    elif (
        line_user_id
        and state == "awaiting_trip_location"
        and trip_id is None
    ):
        # Clear the invalid trip location state.
        set_conversation_state(user_id, "idle")

        reply_text = (
            "⚠️ 找不到目前選擇的行程。\n\n"
            "請點選「我的行程」，"
            "重新選擇行程後再新增景點。"
        )

    elif not boundary_service.contains_location(latitude, longitude):
        # Reject exploration locations outside the supported area.
        reply_text = (
            "📍 此位置超出 WAYGO 目前的服務範圍。\n\n"
            "目前支援台北市及新北市的城市步行旅遊規劃。\n\n"
            "請重新傳送大台北地區內的旅遊位置。"
        )
        
    else:
        # Show the category menu for the selected location.
        flex_data = build_explore_category_flex(
            latitude,
            longitude,
            trip_id=trip_id,
            source="trip" if trip_id is not None else "location",
            trip_name=trip_name,
        )

        reply_message = FlexMessage(
            alt_text="WAYGO 探索景點 - 選擇旅遊分類",
            contents=FlexContainer.from_dict(flex_data),
        )

        # Clear the location input state after successful processing.
        if line_user_id and state == "awaiting_trip_location":
            set_conversation_state(user_id, "idle")

    reply_to_line(
        event.reply_token,
        reply_message
        if reply_message is not None
        else TextMessage(text=reply_text),
    )
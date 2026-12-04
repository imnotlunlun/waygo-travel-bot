"""Handle LINE Flex Message postback actions."""

from threading import Thread
from urllib.parse import parse_qs

from linebot.v3.messaging import (
    TextMessage,
    FlexMessage,
    FlexContainer,
)

from backend.repositories.user_repository import get_or_create_user
from backend.repositories.poi_repository import get_nearby_pois

from backend.repositories.trip_repository import (
    get_user_trips,
    get_user_trip,
    get_active_trip,
    select_user_trip,
    delete_user_trip,
)

from backend.repositories.conversation_repository import (
    set_conversation_state,
)

from backend.repositories.trip_poi_repository import (
    add_poi_to_trip,
    get_trip_pois,
)

from backend.line_ui.trip_flex import (
    build_trip_flex,
    build_trip_pois_flex,
    build_delete_trip_confirm_flex,
)

from backend.line_ui.landmark_flex import build_landmark_flex
from backend.line_ui.explore_flex import build_explore_category_flex
from backend.line_ui.poi_flex import build_poi_flex

from backend.config.poi_categories import POI_CATEGORIES

from backend.services.landmark_service import get_recommended_landmarks
from backend.services.itinerary_planning_service import MAX_POIS
from backend.services.route_planning_task import run_route_planning
from backend.services.line_messaging_service import reply_to_line
from backend.services.visit_duration_service import get_visit_duration

def handle_postback(event, boundary_service):
    """Handle LINE Flex Message postback actions."""

    line_user_id = getattr(event.source, "user_id", None)

    # Default to a text reply unless a Flex Message is created.
    reply_message = None

    if not line_user_id:
        reply_text = "目前無法辨識使用者，請稍後再試。"

    else:
        # Parse the postback data.
        params = parse_qs(event.postback.data)
        action = params.get("action", [""])[0]

        if action == "more_landmarks":
            # Read and validate the requested page.
            page_text = params.get("page", [""])[0]

            try:
                page = int(page_text)
            except ValueError:
                page = -1

            if page < 0:
                reply_text = "無效的推薦地標頁碼。"

            else:
                landmarks = get_recommended_landmarks()
                flex_data = build_landmark_flex(
                    landmarks,
                    page=page,
                )

                if not flex_data:
                    reply_text = "目前沒有更多推薦地標。"

                else:
                    reply_message = FlexMessage(
                        alt_text=f"WAYGO 推薦地標｜第 {page + 1} 批",
                        contents=FlexContainer.from_dict(flex_data),
                    )

        elif action == "explore_landmark":
            # Read the landmark coordinates.
            lat_text = params.get("lat", [""])[0]
            lon_text = params.get("lon", [""])[0]
            landmark_id_text = params.get("landmark_id", [""])[0]

            try:
                latitude = float(lat_text)
                longitude = float(lon_text)
                landmark_id = int(landmark_id_text)

                if (
                    not (-90 <= latitude <= 90)
                    or not (-180 <= longitude <= 180)
                    or landmark_id <= 0
                ):
                    raise ValueError("Invalid landmark data.")

                # Resolve the selected recommended landmark.
                landmark = next(
                    (
                        item
                        for item in get_recommended_landmarks()
                        if item["id"] == landmark_id
                    ),
                    None,
                )

                if landmark is None:
                    raise ValueError("Landmark not found.")

                # Use the verified landmark information.
                landmark_name = landmark["name"]
                latitude = landmark["latitude"]
                longitude = landmark["longitude"]

            except (ValueError, TypeError):
                reply_text = "⚠️ 地標位置無效，請重新選擇地標。"

            else:
                # Clear the previous conversation state.
                user_id = get_or_create_user(line_user_id)
                set_conversation_state(user_id, "idle")

                # Build the category menu with landmark context.
                flex_data = build_explore_category_flex(
                    latitude,
                    longitude,
                    source="landmark",
                    landmark_id=landmark_id,
                    landmark_name=landmark_name,
                )

                reply_message = FlexMessage(
                    alt_text="WAYGO 地標周邊探索",
                    contents=FlexContainer.from_dict(flex_data),
                )

        elif action in ("explore_category", "explore_more"):
            # Read the search center, category and page offset.
            lat_text = params.get("lat", [""])[0]
            lon_text = params.get("lon", [""])[0]
            category_key = params.get("category", ["all"])[0]

            # Preserve the trip context.
            trip_id = params.get("trip_id", [None])[0]
            trip_data = f"&trip_id={trip_id}" if trip_id else ""

            # Read the exploration source.
            source = params.get("source", [None])[0]
            landmark_id_text = params.get("landmark_id", [None])[0]

            landmark_id = None
            landmark_name = None
            trip_name = None

            # Support existing exploration cards.
            if source is None:
                source = "trip" if trip_id else "location"

            offset_text = (
                "0"
                if action == "explore_category"
                else params.get("offset", [""])[0]
            )

            try:
                latitude = float(lat_text)
                longitude = float(lon_text)
                offset = int(offset_text)

                                # Validate the exploration source.
                if source not in ("location", "landmark", "trip"):
                    raise ValueError("Invalid exploration source.")

                # Validate the source context.
                if (source == "trip") != (trip_id is not None):
                    raise ValueError("Invalid trip context.")

                if source != "landmark" and landmark_id_text is not None:
                    raise ValueError("Invalid landmark context.")

                # Resolve the landmark information.
                if source == "landmark":
                    if landmark_id_text is None:
                        raise ValueError("Missing landmark ID.")

                    landmark_id = int(landmark_id_text)

                    landmark = next(
                        (
                            item
                            for item in get_recommended_landmarks()
                            if item["id"] == landmark_id
                        ),
                        None,
                    )

                    if landmark is None:
                        raise ValueError("Landmark not found.")

                    # Use the verified landmark information.
                    landmark_name = landmark["name"]
                    latitude = landmark["latitude"]
                    longitude = landmark["longitude"]

                # Validate the requested trip and its ownership.
                if trip_id is not None:
                    trip_id = int(trip_id)

                    if trip_id <= 0:
                        raise ValueError("Invalid trip ID.")

                    user_id = get_or_create_user(line_user_id)

                    trip = get_user_trip(user_id, trip_id)

                    if trip is None:
                        raise ValueError("Trip access denied.")

                    trip_name = trip["name"]

                if (
                    not (-90 <= latitude <= 90)
                    or not (-180 <= longitude <= 180)
                    or offset < 0
                    or offset % 5 != 0
                    or (
                        category_key != "all"
                        and category_key not in POI_CATEGORIES
                    )   
                ):
                    raise ValueError("Invalid pagination data.")
                # Validate the supported exploration area.
                if not boundary_service.contains_location(latitude, longitude):
                    raise ValueError("Outside supported area.")

            except (ValueError, TypeError) as error:
                if str(error) == "Outside supported area.":
                    reply_text = (
                        "📍 此位置超出 WAYGO 目前的服務範圍。\n\n"
                        "目前支援台北市及新北市的城市步行旅遊規劃。\n\n"
                        "請重新傳送大台北地區內的旅遊位置。"
                    )
                else:
                    reply_text = (
                        "⚠️ 景點搜尋資訊無效，或行程已無法存取。\n\n"
                        "請重新探索景點或選擇行程。"
                    )

            else:

                # Preserve the exploration source for pagination.
                source_data = f"&source={source}"

                if landmark_id is not None:
                    source_data += f"&landmark_id={landmark_id}"

                # Build the exploration source label.
                if source == "landmark":
                    source_label = f"{landmark_name}周邊"

                elif source == "trip":
                    source_label = f"{trip_name}・自訂探索位置"

                else:
                    source_label = "自訂探索位置"

                # Resolve the selected category.
                categories = (
                    None
                    if category_key == "all"
                    else POI_CATEGORIES[category_key]["categories"]
                )

                nearby_pois = get_nearby_pois(
                    latitude,
                    longitude,
                    radius_km=3,
                    exclude_artwork=True,
                    categories=categories,
                )

                if offset >= len(nearby_pois):
                    reply_text = "目前沒有更多景點可以探索。"

                else:
                    # Show the next five POIs without duplicates.
                    page_pois = nearby_pois[offset:offset + 5]

                    more_data = None

                    if offset + 5 < len(nearby_pois):
                        more_data = (
                            "action=explore_more"
                            f"&offset={offset + 5}"
                            f"&lat={latitude}"
                            f"&lon={longitude}"
                            f"&category={category_key}"
                            f"{trip_data}"
                            f"{source_data}"
                        )

                    flex_data = build_poi_flex(
                        page_pois,
                        limit=5,
                        more_data=more_data,
                        trip_id=trip_id,
                        source_label=source_label,
                    )

                    reply_message = FlexMessage(
                        alt_text=(
                            f"WAYGO 探索景點 "
                            f"{offset + 1}–{offset + len(page_pois)}"
                        ),
                        contents=FlexContainer.from_dict(flex_data),
                    )

        elif action == "more_trips":
            offset_text = params.get("offset", ["0"])[0]

            try:
                offset = int(offset_text)

                if offset < 0:
                    raise ValueError("Invalid offset.")

            except (ValueError, TypeError):
                reply_text = "⚠️ 無效的分頁資訊，請重新點選「我的行程」。"

            else:
                # Load only trips belonging to the current user.
                user_id = get_or_create_user(line_user_id)
                trips = get_user_trips(user_id)

                if offset >= len(trips):
                    reply_text = "目前沒有更多行程，請重新點選「我的行程」。"

                else:
                    # Build the requested page of trip cards.
                    flex_data = build_trip_flex(
                        trips,
                        offset=offset,
                        page_size=5,
                    )

                    reply_message = FlexMessage(
                        alt_text="WAYGO 我的行程 - 更多行程",
                        contents=FlexContainer.from_dict(flex_data),
                    )

        elif action == "request_delete_trip":
            trip_id_text = params.get("trip_id", [""])[0]

            try:
                trip_id = int(trip_id_text)

                if trip_id <= 0:
                    raise ValueError("Invalid trip ID.")

            except (ValueError, TypeError):
                reply_text = "⚠️ 無效的行程編號，請重新選擇。"

            else:
                user_id = get_or_create_user(line_user_id)

                # Find the trip and verify ownership.
                trip = get_user_trip(user_id, trip_id)

                if trip is None:
                    reply_text = (
                        "⚠️ 找不到這個行程，"
                        "或你沒有權限管理此行程。"
                    )

                else:
                    # Show confirmation without deleting any data.
                    flex_data = build_delete_trip_confirm_flex(trip)

                    reply_message = FlexMessage(
                        alt_text="WAYGO 確認刪除行程",
                        contents=FlexContainer.from_dict(flex_data),
                    )

        
        elif action == "confirm_delete_trip":
            trip_id_text = params.get("trip_id", [""])[0]

            try:
                trip_id = int(trip_id_text)

                if trip_id <= 0:
                    raise ValueError("Invalid trip ID.")

            except (ValueError, TypeError):
                reply_text = "⚠️ 無效的行程編號，請重新選擇。"

            else:
                user_id = get_or_create_user(line_user_id)

                # Delete only a trip owned by this user.
                deleted_trip = delete_user_trip(user_id, trip_id)

                if deleted_trip:
                    reply_text = (
                        "✅ 行程已成功刪除！\n\n"
                        f"🗓️ {deleted_trip['name']}\n\n"
                        "相關行程景點與規劃路線已一併刪除。\n"
                        "你可以點選「我的行程」查看剩餘行程。"
                    )
                else:
                    reply_text = (
                        "⚠️ 找不到這個行程，"
                        "或你沒有權限刪除此行程。"
                    )


        elif action == "cancel_delete_trip":
            # Cancel deletion without changing any trip data.
            reply_text = (
                "✅ 已取消刪除行程。\n\n"
                "你的行程已保留，"
                "可以點選「我的行程」繼續查看。"
            )

        elif action == "edit_visit_duration":
            trip_id_text = params.get("trip_id", [""])[0]
            poi_id_text = params.get("poi_id", [""])[0]

            try:
                trip_id = int(trip_id_text)
                poi_id = int(poi_id_text)

                if trip_id <= 0 or poi_id <= 0:
                    raise ValueError("Invalid trip or POI ID.")

            except (ValueError, TypeError):
                reply_text = (
                    "⚠️ 景點資料無效，請重新開啟「我的行程」。"
                )

            else:
                user_id = get_or_create_user(line_user_id)
                trip = get_user_trip(user_id, trip_id)
                selected_pois = (
                    get_trip_pois(user_id, trip_id)
                    if trip
                    else None
                )
                selected_poi = next(
                    (
                        poi
                        for poi in (selected_pois or [])
                        if poi["id"] == poi_id
                    ),
                    None,
                )

                if not trip or selected_poi is None:
                    reply_text = (
                        "⚠️ 找不到這個行程景點，"
                        "或你沒有操作權限。請重新選擇行程。"
                    )

                else:
                    set_conversation_state(
                        user_id,
                        "awaiting_visit_duration",
                        pending_trip_id=trip_id,
                        pending_poi_id=poi_id,
                    )

                    current_duration = selected_poi.get(
                        "custom_visit_duration_minutes"
                    )
                    if current_duration is None:
                        current_duration = get_visit_duration(
                            selected_poi.get("category")
                        )
                        current_label = (
                            f"目前使用類別預設：約 "
                            f"{current_duration} 分鐘。"
                        )
                    else:
                        current_label = (
                            f"目前自訂時間：{current_duration} 分鐘。"
                        )

                    reply_text = (
                        f"⏱️ 設定「{selected_poi['name']}」的停留時間\n\n"
                        f"{current_label}\n\n"
                        "請輸入 5–480 的整數分鐘數，例如：90。\n"
                        "輸入「預設」可恢復類別預估時間；"
                        "輸入「取消」可取消設定。"
                    )

        elif action == "plan_route":
            trip_id_text = params.get("trip_id", [""])[0]
            mode = params.get("mode", [""])[0]

            try:
                trip_id = int(trip_id_text)

                if trip_id <= 0 or mode not in ("flexible", "fixed"):
                    raise ValueError("Invalid route planning data.")

            except (ValueError, TypeError):
                reply_text = "無效的規劃資料，請重新操作。"

            else:
                # Resolve the user and verify trip ownership.
                user_id = get_or_create_user(line_user_id)
                trip = get_user_trip(user_id, trip_id)

                if not trip:
                    reply_text = "找不到行程，或沒有存取權限。"

                else:
                    selected_pois = get_trip_pois(user_id, trip_id)

                    if selected_pois is None:
                        reply_text = "無法讀取行程景點。"

                    elif len(selected_pois) < 2:
                        reply_text = "請先新增至少 2 個景點。"

                    elif len(selected_pois) > MAX_POIS:
                        reply_text = f"目前最多支援 {MAX_POIS} 個景點，請先調整景點數量。"

                    elif mode == "flexible":
                        # Clear the previous conversation state.
                        set_conversation_state(user_id, "idle")

                        # Start route optimization without a fixed start.
                        Thread(
                            target=run_route_planning,
                            args=(
                                line_user_id,
                                user_id,
                                trip_id,
                                trip["name"],
                                None,
                            ),
                            daemon=True,
                        ).start()

                        reply_text = (
                            "🗺️ WAYGO 正在規劃路線！\n\n"
                            f"📋 {trip['name']}\n"
                            f"📍 已選景點：{len(selected_pois)} 個\n"
                            "🚶 規劃模式：智慧最佳化\n\n"
                            "系統將自動安排最佳起點、終點及景點順序，"
                            "完成後會傳送 LINE 訊息。"
                        )

                    else:
                        # Store the trip context for the selected start.
                        set_conversation_state(
                            user_id,
                            "awaiting_route_start",
                            pending_trip_id=trip_id,
                        )

                        reply_text = (
                            "📍 請指定您的出發位置\n\n"
                            f"📋 行程：{trip['name']}\n\n"
                            "請點擊 LINE 聊天室左下方的「＋」，"
                            "選擇「位置資訊」。\n\n"
                            "您可以分享目前位置，"
                            "也可以搜尋飯店、捷運站或移動地圖標記，"
                            "選擇預計出發的位置。\n\n"
                            "🚶 WAYGO 將從指定位置開始，"
                            "為您安排最佳步行路線。\n\n"
                            "若要取消，請選擇其他功能。"
                        )

        elif action == "select_trip":
            trip_id_text = params.get("trip_id", [""])[0]

            try:
                trip_id = int(trip_id_text)

                if trip_id <= 0:
                    raise ValueError("Invalid trip ID.")

            except (ValueError, TypeError):
                reply_text = "無效的行程編號，請重新選擇。"

            else:
                # Resolve the LINE user to the database user.
                user_id = get_or_create_user(line_user_id)

                # Verify ownership and save the active trip.
                trip = select_user_trip(user_id, trip_id)

                if trip:
                    # Clear the previous conversation state.
                    set_conversation_state(user_id, "idle")

                    # Load selected POIs after selecting a trip.
                    selected_pois = get_trip_pois(
                        user_id,
                        trip["id"],
                    )

                    if selected_pois is None:
                        reply_text = (
                            "⚠️ 無法讀取行程景點，"
                            "請稍後再試。"
                        )

                    else:
                        # Build the trip POI Flex Message.
                        flex_data = build_trip_pois_flex(
                            trip,
                            selected_pois,
                        )

                        reply_message = FlexMessage(
                            alt_text=f"WAYGO 行程景點 - {trip['name']}",
                            contents=FlexContainer.from_dict(flex_data),
                        )

                else:
                    reply_text = (
                        "找不到這個行程，"
                        "或你沒有權限選擇此行程。"
                    )

        elif action == "add_poi":
            poi_id_text = params.get("poi_id", [""])[0]
            trip_id_text = params.get("trip_id", [None])[0]

            try:
                poi_id = int(poi_id_text)

                if poi_id <= 0:
                    raise ValueError("Invalid POI ID.")

            except (ValueError, TypeError):
                reply_text = "⚠️ 無效的景點編號，請重新選擇。"

            else:
                user_id = get_or_create_user(line_user_id)

                # Resolve the requested trip without changing the active trip.
                if trip_id_text is not None:
                    try:
                        trip_id = int(trip_id_text)

                        if trip_id <= 0:
                            raise ValueError("Invalid trip ID.")

                    except (ValueError, TypeError):
                        active_trip = None

                    else:
                        active_trip = get_user_trip(user_id, trip_id)

                else:
                    # Preserve the existing free exploration behavior.
                    active_trip = get_active_trip(user_id)

                if not active_trip:
                    if trip_id_text is not None:
                        reply_text = (
                            "⚠️ 指定行程不存在或你沒有操作權限。\n\n"
                            "請重新選擇行程後再試。"
                        )

                    else:
                        reply_text = (
                            "⚠️ 尚未選擇行程。\n\n"
                            "請先點選「我的行程」，"
                            "選擇行程後再加入景點。"
                        )

                else:
                    result = add_poi_to_trip(
                        user_id,
                        active_trip["id"],
                        poi_id,
                    )

                    if result["status"] == "added":
                        # Load the updated POI list after a successful addition.
                        selected_pois = get_trip_pois(
                            user_id,
                            active_trip["id"],
                        )

                        if selected_pois is not None:
                            # Build the updated trip card.
                            flex_data = build_trip_pois_flex(
                                active_trip,
                                selected_pois,
                            )

                            reply_message = FlexMessage(
                                alt_text="景點加入成功！查看最新行程景點",
                                contents=FlexContainer.from_dict(flex_data),
                            )

                        else:
                            reply_text = (
                                "✅ 景點加入成功！\n\n"
                                f"📍 景點：{result['poi']['name']}\n"
                                "⚠️ 暫時無法載入最新景點清單。"
                            )

                    elif result["status"] == "already_exists":
                        reply_text = (
                            "ℹ️ 這個景點已經在行程中了。\n\n"
                            f"📍 景點：{result['poi']['name']}\n"
                            f"🗓️ 行程：{result['trip']['name']}"
                        )

                    else:
                        reply_text = (
                            "⚠️ 無法加入景點，"
                            "請重新選擇後再試。"
                        )

        else:
            reply_text = "目前不支援這個操作。"

    # Reply to the LINE postback event.
    reply_to_line(
        event.reply_token,
        reply_message
        if reply_message is not None
        else TextMessage(text=reply_text),
    )

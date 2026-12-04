"""Handle incoming LINE text messages."""

from linebot.v3.messaging import (
    TextMessage,
    FlexMessage,
    FlexContainer,
)

from backend.repositories.user_repository import get_or_create_user

from backend.repositories.trip_repository import (
    create_trip,
    get_user_trips,
    get_user_trip,
    get_active_trip,
)

from backend.repositories.conversation_repository import (
    get_conversation_state,
    get_pending_visit_duration_target,
    set_conversation_state,
)

from backend.repositories.trip_poi_repository import (
    get_trip_pois,
    set_trip_poi_visit_duration,
)

from backend.line_ui.trip_flex import (
    build_trip_flex,
    build_trip_pois_flex,
)
from backend.line_ui.landmark_flex import build_landmark_flex
from backend.line_ui.route_flex import build_route_mode_flex
from backend.line_ui.help_message import build_help_message

from backend.services.landmark_service import get_recommended_landmarks
from backend.services.itinerary_planning_service import MAX_POIS
from backend.services.line_messaging_service import reply_to_line


def generate_reply(user_message):
    """Generate a reply based on the user's LINE message."""

    # 1. My Trips (handled separately in handle_message)
    if user_message == "我的行程":
        return (
            "📋 我的行程\n\n"
            "正在查詢已儲存的行程。"
        )

    # 3. View Route
    if user_message == "查看路線":
        return (
             "🗺️ WAYGO 查看路線\n\n"
            "請先透過「我的行程」選擇想要規劃的行程，"
            f"並加入 2–{MAX_POIS} 個景點。\n\n"
            "完成後即可使用步行路線規劃功能。"
        )

    # 4. Explore Nearby Attractions
    if user_message in ("探索景點", "附近景點", "附近推薦"):
        return (
            "🔎 WAYGO 探索景點\n\n"

            "想去哪裡旅行呢？\n"
            "請選擇你想探索的旅遊位置。\n\n"

            "📍 操作方式\n"
            "① 點擊 LINE 聊天室左下方的「＋」\n"
            "② 選擇「位置資訊」\n"
            "③ 搜尋地點或移動地圖游標\n"
            "④ 傳送你想探索的位置\n\n"

            "WAYGO 將協助你探索該位置周圍 "
            "3 公里內的景點。\n\n"

            "📍 目前支援台北市、新北市。\n\n" 

            "💡 不限於目前所在位置，"
            "你也可以提前探索未來想去的旅遊目的地！"
        )
    
    # Help
    if user_message == "使用說明":
        return build_help_message()
    
    # Default response
    return (
        "目前無法辨識這個指令。\n\n"
        "請點選下方圖文選單使用功能。"
    )


def handle_message(event):
    """Handle incoming LINE text messages."""

    # Read LINE user information.
    line_user_id = getattr(event.source, "user_id", None)
    user_message = event.message.text.strip()

    # Initialize reply variables for every message.
    reply_text = None
    reply_message = None

    if not line_user_id:
        reply_text = "目前無法辨識使用者，請稍後再試。"

    else:
        # Get or create the database user
        user_id = get_or_create_user(line_user_id)

        # Get the current conversation state
        state = get_conversation_state(user_id)

        
        # 1. Show saved trips
        if user_message == "我的行程":
            set_conversation_state(user_id, "idle")

            trips = get_user_trips(user_id)

            if trips:
                flex_data = build_trip_flex(trips)

                reply_message = FlexMessage(
                    alt_text="WAYGO 我的行程",
                    contents=FlexContainer.from_dict(flex_data),
                )

            else:
                reply_message = TextMessage(
                    text="📋 目前還沒有行程，請點選「建立行程」開始規劃！"
                )

        # 2. Start interactive trip creation
        elif user_message == "建立行程":
            set_conversation_state(user_id, "awaiting_trip_name")

            reply_text = (
                "🧳 開始規劃新旅程！\n\n"
                "請輸入你的行程名稱。\n"
                "例如：西門町一日遊、士林美食之旅\n\n"
                "輸入「取消」可以取消建立行程。"
            )


        # 3. Cancel trip creation
        elif user_message == "取消":
            # Cancel the current pending conversation.
            set_conversation_state(user_id, "idle")

            reply_text = (
                "已取消目前操作。\n\n"
                "請透過下方選單選擇其他功能。"
            )

        # 4. Save or reset a selected POI's custom stay duration.
        elif state == "awaiting_visit_duration" and user_message not in {
            "推薦地標",
            "探索景點",
            "附近景點",
            "附近推薦",
            "臨時加景點",
            "使用說明",
            "查看行程景點",
            "新增景點",
            "選擇景點",
            "查看路線",
        }:
            target = get_pending_visit_duration_target(user_id)

            if target is None:
                set_conversation_state(user_id, "idle")
                reply_text = (
                    "⚠️ 找不到待設定的景點，"
                    "請重新開啟「我的行程」操作。"
                )

            else:
                duration_minutes = None

                if user_message != "預設":
                    try:
                        duration_minutes = int(user_message)
                    except ValueError:
                        duration_minutes = 0

                    if not 5 <= duration_minutes <= 480:
                        reply_text = (
                            "請輸入 5–480 的整數分鐘數，例如：90。\n"
                            "輸入「預設」恢復類別預估時間，"
                            "或輸入「取消」結束設定。"
                        )

                if reply_text is None:
                    updated = set_trip_poi_visit_duration(
                        user_id,
                        target["trip_id"],
                        target["poi_id"],
                        duration_minutes,
                    )
                    set_conversation_state(user_id, "idle")

                    if not updated:
                        reply_text = (
                            "⚠️ 行程或景點已不存在，"
                            "請重新選擇後再試。"
                        )
                    else:
                        trip = get_user_trip(user_id, target["trip_id"])
                        selected_pois = get_trip_pois(
                            user_id,
                            target["trip_id"],
                        )

                        if not trip or selected_pois is None:
                            reply_text = (
                                "✅ 停留時間已更新。"
                                "請重新開啟「我的行程」查看最新資料。"
                            )
                        else:
                            poi = next(
                                (
                                    item
                                    for item in selected_pois
                                    if item["id"] == target["poi_id"]
                                ),
                                None,
                            )

                            if duration_minutes is None:
                                notice = (
                                    f"✅「{poi['name']}」已恢復類別預設停留時間。"
                                    if poi
                                    else "✅ 已恢復類別預設停留時間。"
                                )
                            else:
                                notice = (
                                    f"✅「{poi['name']}」停留時間已設為 "
                                    f"{duration_minutes} 分鐘。"
                                    if poi
                                    else (
                                        "✅ 停留時間已更新為 "
                                        f"{duration_minutes} 分鐘。"
                                    )
                                )

                            flex_data = build_trip_pois_flex(
                                trip,
                                selected_pois,
                                notice=notice,
                            )
                            reply_message = FlexMessage(
                                alt_text="WAYGO 停留時間已更新",
                                contents=FlexContainer.from_dict(flex_data),
                            )
        
        # 5. Process the trip name
        elif user_message.startswith("建立行程 ") or (
            state == "awaiting_trip_name"
            and user_message not in {
                "我的行程",
                "建立行程",
                "推薦地標",
                "新增景點",
                "選擇景點",
                "查看路線",
                "探索景點",
                "附近景點",
                "附近推薦",
                "臨時加景點",
                "使用說明",
                "查看行程景點",
            }
        ):
            # Extract the trip name from either input method.
            if user_message.startswith("建立行程 "):
                trip_name = user_message[len("建立行程 "):].strip()
            else:
                trip_name = user_message

            # Validate the trip name.
            if not trip_name:
                reply_text = "行程名稱不能空白，請重新輸入。"

            elif len(trip_name) > 150:
                reply_text = (
                    "行程名稱不能超過 150 個字元，"
                    "請重新輸入。"
                )

            else:
                # Save the new trip in PostgreSQL.
                trip = create_trip(user_id, trip_name)

                # Reset the conversation state after successful creation.
                set_conversation_state(user_id, "idle")

                reply_text = (
                    "✅ 行程建立成功！\n\n"
                    f"📌 行程名稱：{trip['name']}\n"
                    f"🆔 行程編號：{trip['id']}\n"
                    "📝 狀態：草稿\n\n"

                    "接下來，開始探索你的旅遊景點吧！\n\n"

                    "① 點選「我的行程」並選擇此行程\n"
                    "② 點選「新增景點」探索想去的地方\n\n"

                    "你也可以透過下方選單的"
                    "「推薦地標」或「探索景點」，"
                    "尋找喜歡的旅遊景點。"
                )
        
        # 6. Handle other menu commands
        else:
            if user_message == "推薦地標":
                # Clear the previous conversation state.
                set_conversation_state(user_id, "idle")

                # Load recommended landmarks.
                landmarks = get_recommended_landmarks()

                if not landmarks:
                    reply_text = "目前沒有推薦地標，請稍後再試。"

                else:
                    # Build the recommended landmark carousel.
                    flex_data = build_landmark_flex(landmarks)

                    reply_message = FlexMessage(
                        alt_text="WAYGO 推薦地標",
                        contents=FlexContainer.from_dict(flex_data),
                    )

            elif user_message in ("探索景點", "附近景點", "附近推薦"):
                # Clear the previous conversation state.
                set_conversation_state(user_id, "idle")
                reply_text = generate_reply(user_message)

            elif user_message == "查看行程景點":
                # Clear the previous conversation state.
                set_conversation_state(user_id, "idle")

                active_trip = get_active_trip(user_id)
                    

                if not active_trip:
                    reply_text = (
                        "⚠️ 你還沒有選擇行程。\n\n"
                        "請先點選「我的行程」，"
                        "選擇一個行程後再查看景點。"
                    )

                else:
                    selected_pois = get_trip_pois(
                        user_id,
                        active_trip["id"],
                    )

                    if selected_pois is None:
                        reply_text = (
                            "⚠️ 找不到目前行程，請重新選擇。"
                        )

                    elif not selected_pois:
                        reply_text = (
                            f"📋 {active_trip['name']}\n\n"
                            "目前還沒有加入任何景點。\n\n"
                            "請透過「我的行程」選擇此行程，"
                            "並點選「新增景點」。\n\n"
                            "也可以透過「推薦地標」或"
                            "「探索景點」尋找喜歡的地方。"
                        )

                    else:
                        poi_lines = [
                            f"{index}. {poi['name']}"
                            for index, poi in enumerate(
                                selected_pois,
                                start=1,
                            )
                        ]

                        reply_text = (
                            f"📋 {active_trip['name']}\n\n"
                            "📍 已加入的景點：\n\n"
                            + "\n".join(poi_lines)
                            + f"\n\n共 {len(selected_pois)} 個景點。"
                        )

            elif user_message in ("新增景點", "選擇景點"):
                # Clear the previous conversation state.
                set_conversation_state(user_id, "idle")

                active_trip = get_active_trip(user_id)

                if not active_trip:
                    reply_text = (
                        "⚠️ 你還沒有選擇行程。\n\n"
                        "請先點選「我的行程」，"
                        "選擇想要新增景點的行程。"
                    )

                else:
                    # Wait for the destination location.
                    set_conversation_state(
                        user_id,
                        "awaiting_trip_location",
                    )

                    # Guide the user to share a destination.
                    reply_text = (
                        f"📍 {active_trip['name']} - 新增景點\n\n"
                        "請使用 LINE 聊天室的「＋」功能，"
                        "選擇「位置資訊」。\n\n"
                        "你可以移動地圖游標，"
                        "選擇想要探索的旅遊地點。\n\n"
                        "WAYGO 將協助你搜尋周圍 3 公里內的景點。\n\n"
                        "📍 目前支援台北市、新北市。"
                    )

            elif user_message == "查看路線":
                # Clear the previous conversation state.
                set_conversation_state(user_id, "idle")

                active_trip = get_active_trip(user_id)

                if not active_trip:
                    reply_text = (
                        "⚠️ 尚未選擇行程。\n\n"
                        "請先點選「我的行程」，"
                        "並新增至少 2 個景點，"
                        "即可開始規劃步行路線。"
                    )

                else:
                    selected_pois = get_trip_pois(
                        user_id,
                        active_trip["id"],
                    )

                    if not selected_pois:
                        reply_text = (
                            "⚠️ 此行程尚未加入景點，"
                            "請先選擇景點。"
                        )

                    elif len(selected_pois) < 2:
                        reply_text = (
                            "⚠️ 目前至少需要 2 個景點"
                            "才能規劃步行路線。"
                        )

                    elif len(selected_pois) > MAX_POIS:
                        reply_text = (
                            f"目前最多支援 {MAX_POIS} 個景點，"
                            "請先調整景點數量。"
                        )

                    else:
                        # Display available route planning modes.
                        flex_data = build_route_mode_flex(
                            trip_id=active_trip["id"],
                            trip_name=active_trip["name"],
                            poi_count=len(selected_pois),
                        )

                        reply_message = FlexMessage(
                            alt_text="WAYGO 路線規劃方式",
                            contents=FlexContainer.from_dict(
                                flex_data
                            ),
                        )

            
            elif user_message == "使用說明":
                # Clear the previous conversation state.
                set_conversation_state(user_id, "idle")

                reply_text = build_help_message()

            else:
                reply_text = generate_reply(user_message)


    
    # Send the reply to LINE
    if reply_message is None:
        if reply_text is None:
            reply_text = (
                "⚠️ 無法處理這個指令，請重新操作。"
            )

        reply_message = TextMessage(text=reply_text)

    reply_to_line(event.reply_token, reply_message)

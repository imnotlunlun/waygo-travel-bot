
"""Handle LINE webhook requests for the WAYGO Travel Planner bot."""

import os
from pathlib import Path
from threading import Thread

from dotenv import load_dotenv
from flask import Flask, abort, request, render_template
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import (
    ApiClient,
    Configuration,
    MessagingApi,
    ReplyMessageRequest,
    PushMessageRequest,
    TextMessage,
    FlexMessage,
    FlexContainer,
)
from linebot.v3.webhooks import MessageEvent, TextMessageContent

from backend.repositories.conversation_repository import get_pending_trip_id
from backend.repositories.poi_repository import get_all_pois, get_nearby_pois
from backend.repositories.user_repository import get_or_create_user
from backend.repositories.trip_repository import (
    create_trip,
    get_user_trips,
    select_user_trip,
    get_active_trip,
    get_user_trip,
    delete_user_trip,
)
from backend.line_ui.trip_flex import (
    build_trip_flex,
    build_trip_pois_flex,
    build_delete_trip_confirm_flex,
)
from backend.line_ui.time_formatter import format_duration
from backend.repositories.trip_poi_repository import (
    add_poi_to_trip,
    get_trip_pois,
)
from backend.line_ui.route_flex import build_route_mode_flex
from backend.line_ui.poi_flex import build_poi_flex
from backend.line_ui.explore_flex import build_explore_category_flex
from backend.config.poi_categories import POI_CATEGORIES
from backend.services.landmark_service import get_recommended_landmarks
from backend.line_ui.landmark_flex import build_landmark_flex
from backend.services.itinerary_planning_service import (
    MAX_POIS,
    plan_trip_walking_route,
)
from linebot.v3.webhooks import (
    MessageEvent,
    TextMessageContent,
    LocationMessageContent,
    PostbackEvent,
)
from urllib.parse import parse_qs
from backend.repositories.conversation_repository import (
    get_conversation_state,
    set_conversation_state,
)


# Define the project root directory.
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables.
load_dotenv(BASE_DIR / ".env")

CHANNEL_ACCESS_TOKEN = os.environ["LINE_CHANNEL_ACCESS_TOKEN"]
CHANNEL_SECRET = os.environ["LINE_CHANNEL_SECRET"]


# Initialize Flask with explicit frontend paths.
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "frontend" / "templates"),
    static_folder=str(BASE_DIR / "frontend" / "static"),
    static_url_path="/static",
)

configuration = Configuration(access_token=CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(CHANNEL_SECRET)


# Default attractions for the initial demo
ATTRACTIONS = [
    "淡水老街",
    "淡水漁人碼頭",
    "淡江大橋",
    "沙崙海灘",
    "紅毛城",
    "十三行博物館",
]


def get_attraction_list():
    """Format the predefined attractions."""

    return "\n".join(
        f"{index}. {name}"
        for index, name in enumerate(ATTRACTIONS, start=1)
    )


def format_user_trips(user_id):
    """Format a user's saved trips for LINE."""

    trips = get_user_trips(user_id)

    if not trips:
        return (
            "📋 我的行程\n\n"
            "目前還沒有建立任何行程。\n\n"
            "請點選「建立行程」開始規劃！"
        )

    status_labels = {
        "draft": "草稿",
        "planned": "已規劃",
        "completed": "已完成",
    }

    lines = ["📋 我的行程", ""]

    for index, trip in enumerate(trips[:10], start=1):
        status = status_labels.get(
            trip["status"],
            trip["status"],
        )

        lines.append(
            f"{index}. {trip['name']}\n"
            f"   🆔 行程編號：{trip['id']}\n"
            f"   📝 狀態：{status}"
        )

    if len(trips) > 10:
        lines.append(
            f"目前顯示最新 10 筆，共 {len(trips)} 筆行程。"
        )

    return "\n\n".join(lines)


def generate_reply(user_message):
    """Generate a reply based on the user's LINE message."""

    # 1. My Trips (handled separately in handle_message)
    if user_message == "我的行程":
        return (
            "📋 我的行程\n\n"
            "正在查詢已儲存的行程。"
        )

    # 2. Select Attractions
    if user_message == "選擇景點":
        pois = get_all_pois()

        if not pois:
            return "目前沒有可選擇的景點，請稍後再試。"

        poi_names = [poi["name"] for poi in pois[:15]]

        attraction_list = "\n".join(
            f"{index}. {name}"
            for index, name in enumerate(poi_names, start=1)
        )

        return (
            "🗺️ WAYGO 淡水景點推薦\n\n"
            f"{attraction_list}\n\n"
            "目前先顯示前 15 個景點。\n"
            "景點加入行程功能即將開放。"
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

            "💡 不限於目前所在位置，"
            "你也可以提前探索未來想去的旅遊目的地！"
        )

    # 5. Add an Attraction During a Trip
    if user_message == "臨時加景點":
        return (
            "臨時加景點\n\n"
            "未來可以在旅途中新增景點，"
            "並設定最多願意繞路的時間。\n\n"
            "此功能目前正在開發中。"
        )

    # 6. Help
    if user_message == "使用說明":
        return (
            "🧭 WAYGO 智慧旅遊助手\n"
            "使用說明\n\n"

            "📖 功能介紹\n\n"

            "1. 📋 我的行程\n"
            "查看已建立的行程、管理已選景點，"
            "也可以直接為指定行程新增景點。\n\n"

            "2. ➕ 建立行程\n"
            "輸入行程名稱，"
            "建立專屬的旅遊計畫。\n\n"

            "3. 🏞️ 推薦地標\n"
            "瀏覽 WAYGO 精選旅遊地標，"
            "探索地標周圍 3 公里內的景點，"
            "也可以將喜歡的地標直接加入行程。\n\n"

            "4. 🗺️ 查看路線\n"
            "根據已選景點計算最佳化步行順序，"
            "並提供路線地圖。\n"
            f"目前支援 2–{MAX_POIS} 個景點。\n"
            "可選擇自動最佳化路線，或指定出發位置，"
            "由系統安排建議步行順序。\n\n"

            "5. 🔎 探索景點\n"
            "透過 LINE 分享想前往的旅遊位置，"
            "依照分類探索周圍 3 公里內的景點。\n"
            "不限於目前所在位置。\n"
            "每次顯示最多 5 個景點，"
            "點擊「查看更多」即可繼續瀏覽。\n\n"

            "6. ❓ 使用說明\n"
            "查看 WAYGO 的功能與操作方式。\n\n"

            "━━━━━━━━━━━━━━\n\n"

            "🚶 如何開始規劃旅遊？\n\n"
            "① 建立行程\n"
            "② 選擇想要管理的行程\n"
            "③ 透過推薦地標、探索景點或新增景點尋找景點\n"
            "④ 將喜歡的景點加入行程\n"
            "⑤ 點擊查看路線，取得最佳化步行路線\n\n"

            "━━━━━━━━━━━━━━\n\n"

            "💡 小提醒\n\n"
            "・目前景點資料以淡水地區為主。\n"
            "・景點資訊來自 OpenStreetMap。\n"
            "・實際營業時間及交通狀況請以現場資訊為準。\n\n"

            "✨ WAYGO，讓旅遊規劃更簡單！"
        )


    # Default response
    return (
        "目前無法辨識這個指令。\n\n"
        "請點選下方圖文選單使用功能。"
    )


def push_route_result(line_user_id, message_text):
    """Push a route planning result to a LINE user."""

    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        line_bot_api.push_message(
            PushMessageRequest(
                to=line_user_id,
                messages=[
                    TextMessage(text=message_text)
                ],
            )
        )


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


            # Build the detailed walking itinerary.
            route_lines = []
            poi_number = 1

            for index, location in enumerate(
                result["ordered_locations"]
            ):
                # Display the walking segment before each stop.
                if index > 0:
                    distance = location["distance_from_previous_km"]
                    walking_minutes = location[
                        "walking_minutes_from_previous"
                    ]

                    route_lines.append(
                        f"    ↓\n"
                        f"    🚶 步行 {format_duration(walking_minutes)}\n"
                        f"    📏 距離 {distance:.2f} km\n"
                        f"    ↓"
                    )

                # Display the external starting location.
                if location["id"] is None:
                    route_lines.append(
                        f"🚩 起點：{location['name']}"
                    )

                # Display the POI and its estimated visit duration.
                else:
                    route_lines.append(
                        f"{poi_number}. {location['name']}\n"
                        f"🕒 預估停留："
                        f"{format_duration(location['visit_duration_minutes'])}"
                    )
                    poi_number += 1

            # Build the final itinerary summary.
            message_text = (
                f"🗺️ WAYGO 路線規劃完成！\n\n"
                f"📋 {trip_name}\n\n"
                "📍 建議旅遊行程\n\n"
                + "\n\n".join(route_lines)
                + "\n\n"
                "━━━━━━━━━━━━━━\n"
                "📊 行程總計\n\n"
                f"📍 旅遊景點：{poi_number - 1} 個\n"
                f"📏 總步行距離："
                f"{result['total_walking_distance_km']:.2f} km\n"
                f"🚶 總步行時間："
                f"{format_duration(result['total_walking_minutes'])}\n"
                f"🕒 總停留時間："
                f"{format_duration(result['total_visit_minutes'])}\n"
                f"⏱️ 預估總旅遊時間："
                f"{format_duration(result['total_trip_minutes'])}\n\n"
                "━━━━━━━━━━━━━━\n\n"
                "ℹ️ 步行時間以時速 3.5 km 估算。\n"
                "景點停留時間依景點類型預估，"
                "不包含額外休息及排隊時間。\n\n"
                "🗺️ 查看 WAYGO 互動地圖：\n"
                f"{map_url}"
            )

    except Exception as error:
        app.logger.exception("Route planning failed: %s", error)

        message_text = (
            f"⚠️ {trip_name}\n\n"
            "路線規劃暫時失敗，請稍後再試。"
        )

    try:
        push_route_result(line_user_id, message_text)

    except Exception as error:
        app.logger.exception("LINE route push failed: %s", error)

@app.route("/api/trips/<int:trip_id>/pois")
def get_map_trip_pois(trip_id):
    from flask import jsonify
    from backend.repositories.trip_poi_repository import get_trip_pois

    # Temporary local test using the existing test user.
    pois = get_trip_pois(1, trip_id)

    if pois is None:
        return jsonify({"error": "Trip not found"}), 404

    return jsonify({
        "trip_id": trip_id,
        "pois": [
            {
                "id": poi["id"],
                "name": poi["name"],
                "latitude": float(poi["latitude"]),
                "longitude": float(poi["longitude"])
            }
            for poi in pois
        ]
    })

@app.route("/api/trips/<int:trip_id>/itinerary", methods=["GET"])
def get_map_trip_itinerary(trip_id):
    """Return the saved itinerary for local testing."""
    from flask import jsonify, request
    from backend.repositories.itinerary_repository import get_current_itinerary
    from backend.services.opening_hours_service import resolve_opening_hours

    app.logger.warning("Map API request remote_addr=%s", request.remote_addr)

    # Require a valid, time-limited map access token.
    from itsdangerous import BadSignature, SignatureExpired
    from backend.services.map_link_service import verify_map_token

    token = request.args.get("token", "")

    try:
        token_data = verify_map_token(token)
    except SignatureExpired:
        return jsonify({"error": "Map link expired"}), 403
    except BadSignature:
        return jsonify({"error": "Invalid map link"}), 403

    if token_data.get("trip_id") != trip_id:
        return jsonify({"error": "Trip mismatch"}), 403

    
    # Verify that the token user owns this trip.
    from backend.repositories.itinerary_repository import get_database_connection

    token_user_id = token_data.get("user_id")

    with get_database_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT 1
                FROM trips
                WHERE id = %s AND user_id = %s
                """,
                (trip_id, token_user_id),
            )
            owns_trip = cursor.fetchone() is not None

    if not owns_trip:
        return jsonify({"error": "Access denied"}), 403


    itinerary = get_current_itinerary(trip_id)

    if itinerary is None:
        return jsonify({"error": "No saved itinerary found"}), 404

    # Resolve opening hours for map display only.
    for location in itinerary["ordered_locations"]:

        # Skip the external starting location.
        if location["id"] is None:
            continue

        hours_info = resolve_opening_hours(
            name=location.get("name"),
            category=location.get("category"),
            opening_hours=location.get("opening_hours"),
        )

        location.update(hours_info)

    return jsonify(itinerary)


@app.route("/map", methods=["GET"])
def show_map():
    """Display the WAYGO interactive map."""
    return render_template("map.html")

@app.route("/", methods=["GET"])
def home():
    """Check whether the Flask server is running."""

    return "WAYGO Travel Bot is running!"


@app.route("/callback", methods=["POST"])
def callback():
    """Receive and validate LINE webhook requests."""

    signature = request.headers.get("X-Line-Signature", "")
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)

    except InvalidSignatureError:
        abort(400)

    return "OK"


@handler.add(MessageEvent, message=LocationMessageContent)
def handle_location_message(event):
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

    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        line_bot_api.reply_message(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[
                    reply_message
                    if reply_message is not None
                    else TextMessage(text=reply_text)
                ],
            )
        )




@handler.add(MessageEvent, message=TextMessageContent)
def handle_message(event):
    """Handle incoming LINE text messages."""

    # Read LINE user information
    line_user_id = getattr(event.source, "user_id", None)
    reply_message = None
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
                "例如：淡水一日遊、台南美食之旅\n\n"
                "輸入「取消」可以取消建立行程。"
            )


        # 3. Cancel trip creation
        elif user_message == "取消" and state == "awaiting_trip_name":
            set_conversation_state(user_id, "idle")

            reply_text = (
                "已取消建立行程。\n"
                "你可以隨時點選「建立行程」重新開始。"
            )
        
        # 4. Process the trip name
        elif state == "awaiting_trip_name" and user_message not in {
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
        }:
            if not user_message:
                reply_text = "行程名稱不能空白，請重新輸入。"

            elif len(user_message) > 150:
                reply_text = (
                    "行程名稱不能超過 150 個字元，"
                    "請重新輸入。"
                )

            else:
                # Save the new trip in PostgreSQL
                trip = create_trip(user_id, user_message)

                # Reset conversation state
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

        # 5. Support the original one-line command
        elif user_message.startswith("建立行程 "):
            trip_name = user_message[len("建立行程 "):].strip()

            if not trip_name:
                reply_text = (
                    "請輸入行程名稱，"
                    "例如：建立行程 淡水一日遊"
                )

            elif len(trip_name) > 150:
                reply_text = "行程名稱不能超過 150 個字元。"

            else:
                trip = create_trip(user_id, trip_name)

                reply_text = (
                    "✅ 行程建立成功！\n\n"
                    f"📌 行程名稱：{trip['name']}\n"
                    f"🆔 行程編號：{trip['id']}\n"
                    "📝 狀態：草稿\n\n"
                    "接下來，開始探索你的旅遊景點吧！\n\n"
                    "① 點選「我的行程」並選擇此行程\n"
                    "② 點選「新增景點」探索想去的地方\n\n"
                    "你也可以透過「推薦地標」或「探索景點」，"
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

            elif user_message == "新增景點":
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
                        "WAYGO 將協助你搜尋周圍 3 公里內的景點。"
                    )

            elif user_message == "選擇景點":
                active_trip = get_active_trip(user_id)

                if not active_trip:
                    reply_message = TextMessage(
                        text=(
                            "⚠️ 你還沒有選擇行程。\n\n"
                            "請先點選「我的行程」，"
                            "選擇一個行程後再新增景點。"
                        )
                    )

                else:
                    # Read POIs from PostgreSQL.
                    pois = get_all_pois()

                    if pois:
                        flex_data = build_poi_flex(pois)

                        reply_message = FlexMessage(
                            alt_text=(
                                f"WAYGO 景點選擇 - {active_trip['name']}"
                            ),
                            contents=FlexContainer.from_dict(
                                flex_data
                            ),
                        )

                    else:
                        reply_message = TextMessage(
                            text="目前沒有可選擇的景點。"
                        )

            
            elif user_message == "查看路線":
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
                            f"目前最多支援 {MAX_POIS} 個景點，請先調整景點數量。"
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

            
            else:
                reply_text = generate_reply(user_message)


    
     # Send the reply to LINE
    if reply_message is None:
        if reply_text is None:
            reply_text = (
                "⚠️ 無法處理這個指令，請重新操作。"
            )

        reply_message = TextMessage(text=reply_text)


    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        line_bot_api.reply_message(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[reply_message],
            )
        )





@handler.add(PostbackEvent)
def handle_postback(event):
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

            except (ValueError, TypeError):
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
                trips = get_user_trips(user_id)
                trip = next(
                    (item for item in trips if item["id"] == trip_id),
                    None,
                )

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
    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        line_bot_api.reply_message(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[
                    reply_message
                    if reply_message is not None
                    else TextMessage(text=reply_text)
                ],
            )
        )

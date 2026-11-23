
"""Handle LINE webhook requests for the WAYGO Travel Planner bot."""

import os
from pathlib import Path
from threading import Thread

from dotenv import load_dotenv
from flask import Flask, abort, request
from flask import Flask, request, abort, render_template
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

from poi_repository import get_all_pois
from user_repository import get_or_create_user
from trip_repository import (
    create_trip,
    get_user_trips,
    select_user_trip,
    get_active_trip,
)
from trip_flex import build_trip_flex, build_trip_pois_flex
from trip_poi_repository import (
    add_poi_to_trip,
    get_trip_pois,
)
from poi_flex import build_poi_flex
from itinerary_planning_service import plan_trip_walking_route
from linebot.v3.webhooks import (
    MessageEvent,
    TextMessageContent,
    PostbackEvent,
)
from urllib.parse import parse_qs
from conversation_repository import (
    get_conversation_state,
    set_conversation_state,
)


# Load environment variables
load_dotenv(Path(__file__).resolve().parent / ".env")

CHANNEL_ACCESS_TOKEN = os.environ["LINE_CHANNEL_ACCESS_TOKEN"]
CHANNEL_SECRET = os.environ["LINE_CHANNEL_SECRET"]


# Initialize Flask and LINE Bot
app = Flask(__name__)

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
            "查看路線\n\n"
            "路線規劃功能正在開發中。\n"
            "請先建立行程並選擇景點。"
        )

    # 4. Nearby Attractions
    if user_message in ("探索景點","附近景點", "附近推薦"):
        return (
            "探索景點\n\n"
            f"{get_attraction_list()}\n\n"
            "目前為固定淡水景點清單，"
            "尚未依照使用者目前位置進行推薦。"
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
            "1. 📋 我的行程\n"
            "查看已建立的旅程與景點清單。\n\n"
            "2. ➕ 建立行程\n"
            "建立新的旅遊行程。\n\n"
            "3. 📍 選擇景點\n"
            "將喜歡的景點加入目前行程。\n\n"
            "4. 🗺️ 查看路線\n"
            "路線規劃功能正在開發中。\n\n"
            "5. 🔎 探索景點\n"
            "瀏覽景點資訊，目前提供固定淡水景點清單。\n\n"
            "6. ❓ 使用說明\n"
            "查看 WAYGO 的功能與操作方式。\n\n"
            "✨ WAYGO 持續開發中，"
            "未來將加入智慧路線規劃與更多旅遊景點。"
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
            from itinerary_repository import save_optimized_itinerary

            save_optimized_itinerary(
                trip_id=trip_id,
                ordered_locations=result["ordered_locations"],
                total_walking_minutes=result["total_walking_minutes"],
            )

            # Generate a temporary link to the saved itinerary map.
            from map_link_service import generate_map_token

            map_token = generate_map_token(trip_id, user_id)
            public_base_url = os.environ["WAYGO_PUBLIC_BASE_URL"].rstrip("/")

            map_url = (
                f"{public_base_url}/map"
                f"?trip_id={trip_id}&token={map_token}"
            )


            route_lines = [
                f"{index}. {location['name']}"
                for index, location in enumerate(
                    result["ordered_locations"]
                )
            ]

            message_text = (
                f"🗺️ WAYGO 路線規劃完成！\n\n"
                f"📋 {trip_name}\n\n"
                f"📍 建議景點順序：\n"
                + "\n".join(route_lines)
                + "\n\n"
                + f"🚶 觀光步行預估時間："
                f"{result['total_walking_minutes']} 分鐘\n"
                "📏 步行速度：3.5 km/h\n\n"
                "ℹ️ 根據道路路線距離估算，"
                "不包含景點停留及休息時間。\n\n"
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
    from trip_poi_repository import get_trip_pois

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
    from itinerary_repository import get_current_itinerary

    app.logger.warning("Map API request remote_addr=%s", request.remote_addr)

    # Require a valid, time-limited map access token.
    from itsdangerous import BadSignature, SignatureExpired
    from map_link_service import verify_map_token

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
    from itinerary_repository import get_database_connection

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
        elif state == "awaiting_trip_name":

            # Allow menu commands to interrupt trip creation
            menu_commands = {
                "選擇景點",
                "查看路線",
                "探索景點",
                "附近景點",
                "附近推薦",
                "臨時加景點",
                "使用說明",
            }

            if user_message in menu_commands:
                set_conversation_state(user_id, "idle")
                reply_text = generate_reply(user_message)

            elif not user_message:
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
                    "接下來可以點選「選擇景點」瀏覽景點！"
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
                    "接下來可以點選「選擇景點」瀏覽景點！"
                )

        
        # 6. Handle other menu commands
        else:
            if user_message == "查看行程景點":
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
                            "目前還沒有加入任何景點。\n"
                            "請點選「選擇景點」開始新增。"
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
                        "選擇行程後再規劃路線。"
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

                    elif len(selected_pois) > 5:
                        reply_text = (
                            "⚠️ 目前展示版最多支援 5 個景點，"
                            "請先調整景點數量。"
                        )

                    else:
                        start_poi = selected_pois[0]

                        start_location = {
                            "id": start_poi["id"],
                            "name": start_poi["name"],
                            "latitude": start_poi["latitude"],
                            "longitude": start_poi["longitude"],
                        }

                        Thread(
                            target=run_route_planning,
                            args=(
                                line_user_id,
                                user_id,
                                active_trip["id"],
                                active_trip["name"],
                                start_location,
                            ),
                            daemon=True,
                        ).start()

                        reply_text = (
                            "🗺️ WAYGO 正在規劃路線！\n\n"
                            f"📋 {active_trip['name']}\n"
                            f"📍 已選景點：{len(selected_pois)} 個\n\n"
                            "系統正在計算建議順序，"
                            "完成後會傳送 LINE 訊息。\n\n"
                            "⚠️ 目前暫以第一個景點作為起點。"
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

        if action == "select_trip":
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

            try:
                poi_id = int(poi_id_text)

                if poi_id <= 0:
                    raise ValueError("Invalid POI ID.")

            except (ValueError, TypeError):
                reply_text = "⚠️ 無效的景點編號，請重新選擇。"

            else:
                user_id = get_or_create_user(line_user_id)
                active_trip = get_active_trip(user_id)

                if not active_trip:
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



if __name__ == "__main__":
    app.run(port=5000)

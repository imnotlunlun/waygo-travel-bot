"""Handle LINE webhook requests for the WAYGO Travel Planner bot."""

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, abort, request
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.webhooks import (
    MessageEvent,
    TextMessageContent,
    LocationMessageContent,
    PostbackEvent,
)

# Define the project root directory.
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables before importing application modules.
load_dotenv(BASE_DIR / ".env")

from backend.api.map_routes import map_bp
from backend.handlers.text_handler import handle_message
from backend.handlers.location_handler import handle_location_message
from backend.handlers.postback_handler import handle_postback
from backend.services.boundary_service import BoundaryService


# Initialize Flask with explicit frontend paths.
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "frontend" / "templates"),
    static_folder=str(BASE_DIR / "frontend" / "static"),
    static_url_path="/static",
)

# Register the map API routes.
app.register_blueprint(map_bp)

# Initialize the LINE webhook handler.
handler = WebhookHandler(os.environ["LINE_CHANNEL_SECRET"])

# Initialize the supported travel area once at startup.
boundary_service = BoundaryService()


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
def dispatch_text_message(event):
    """Dispatch incoming text messages."""

    handle_message(event)


@handler.add(MessageEvent, message=LocationMessageContent)
def dispatch_location_message(event):
    """Dispatch incoming location messages."""

    handle_location_message(event, boundary_service)


@handler.add(PostbackEvent)
def dispatch_postback(event):
    """Dispatch incoming postback actions."""

    handle_postback(event, boundary_service)
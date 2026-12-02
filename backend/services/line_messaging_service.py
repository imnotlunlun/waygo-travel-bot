import os

from linebot.v3.messaging import (
    ApiClient,
    Configuration,
    MessagingApi,
    PushMessageRequest,
    ReplyMessageRequest,
    TextMessage,
)


def get_line_configuration():
    """Create the LINE Messaging API configuration."""
    return Configuration(
        access_token=os.environ["LINE_CHANNEL_ACCESS_TOKEN"]
    )


def push_route_result(line_user_id, message_text):
    """Push a route planning result to a LINE user."""

    with ApiClient(get_line_configuration()) as api_client:
        line_bot_api = MessagingApi(api_client)

        line_bot_api.push_message(
            PushMessageRequest(
                to=line_user_id,
                messages=[
                    TextMessage(text=message_text)
                ],
            )
        )


def reply_to_line(reply_token, reply_message):
    """Reply to an incoming LINE event."""

    with ApiClient(get_line_configuration()) as api_client:
        line_bot_api = MessagingApi(api_client)

        line_bot_api.reply_message(
            ReplyMessageRequest(
                reply_token=reply_token,
                messages=[reply_message],
            )
        )
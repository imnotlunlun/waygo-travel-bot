"""Build recommended landmark Flex Messages for WAYGO."""


def build_landmark_flex(landmarks):
    """Build a carousel of recommended landmarks."""

    if not landmarks:
        return None

    bubbles = []

    # Build one card for each recommended landmark.
    for landmark in landmarks[:12]:
        poi_id = landmark["id"]
        name = landmark["name"]
        latitude = landmark["latitude"]
        longitude = landmark["longitude"]
        description = landmark["description"]

        bubble = {
            "type": "bubble",
            "header": {
                "type": "box",
                "layout": "vertical",
                "backgroundColor": "#244B40",
                "contents": [
                    {
                        "type": "text",
                        "text": "WAYGO · RECOMMENDED",
                        "size": "xs",
                        "color": "#DCE9E2",
                    },
                    {
                        "type": "text",
                        "text": name,
                        "weight": "bold",
                        "size": "xl",
                        "color": "#FFFFFF",
                        "wrap": True,
                    },
                ],
            },
            "body": {
                "type": "box",
                "layout": "vertical",
                "spacing": "md",
                "contents": [
                    {
                        "type": "text",
                        "text": "📍 淡水推薦地標",
                        "size": "sm",
                        "color": "#888888",
                    },
                    {
                        "type": "text",
                        "text": description,
                        "wrap": True,
                        "size": "md",
                    },
                ],
            },
            "footer": {
                "type": "box",
                "layout": "vertical",
                "spacing": "sm",
                "contents": [
                    {
                        "type": "button",
                        "style": "primary",
                        "color": "#244B40",
                        "action": {
                            "type": "postback",
                            "label": "探索周邊景點",
                            "data": (
                                "action=explore_landmark"
                                f"&lat={latitude}"
                                f"&lon={longitude}"
                                f"&landmark_id={poi_id}"
                                "&source=landmark"
                            ),
                        },
                    },
                    {
                        "type": "button",
                        "style": "secondary",
                        "action": {
                            "type": "postback",
                            "label": "加入行程",
                            "data": (
                                "action=add_poi"
                                f"&poi_id={poi_id}"
                            ),
                        },
                    },
                ],
            },
        }

        bubbles.append(bubble)

    return {
        "type": "carousel",
        "contents": bubbles,
    }
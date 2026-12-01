"""Build recommended landmark Flex Messages for WAYGO."""


LANDMARK_PAGE_SIZE = 5


def build_landmark_flex(landmarks, page=0):
    """Build a paginated carousel of recommended landmarks."""

    if not landmarks or page < 0:
        return None

    # Calculate the current page range.
    start_index = page * LANDMARK_PAGE_SIZE
    end_index = start_index + LANDMARK_PAGE_SIZE

    page_landmarks = landmarks[start_index:end_index]

    if not page_landmarks:
        return None

    bubbles = []

    # Build one card for each landmark on the current page.
    for landmark in page_landmarks:
        poi_id = landmark["id"]
        name = landmark.get("display_name", landmark["name"])
        city = landmark.get("city", "")
        district = landmark.get("district", "")

        # Build the landmark location label.
        location_label = "・".join(
            value for value in (city, district) if value
        )

        if not location_label:
            location_label = "推薦地標"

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
                        "text": f"📍 {location_label}",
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

    # Add a pagination card when more landmarks are available.
    if end_index < len(landmarks):
        remaining_count = len(landmarks) - end_index

        total_pages = (
            len(landmarks) + LANDMARK_PAGE_SIZE - 1
        ) // LANDMARK_PAGE_SIZE

        next_page_bubble = {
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
                        "text": "探索更多",
                        "weight": "bold",
                        "size": "xl",
                        "color": "#FFFFFF",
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
                        "text": f"第 {page + 1} / {total_pages} 批",
                        "size": "sm",
                        "color": "#888888",
                    },
                    {
                        "type": "text",
                        "text": (
                            f"還有 {remaining_count} 個推薦地標等你探索！"
                        ),
                        "size": "md",
                        "wrap": True,
                    },
                ],
            },
            "footer": {
                "type": "box",
                "layout": "vertical",
                "contents": [
                    {
                        "type": "button",
                        "style": "primary",
                        "color": "#244B40",
                        "action": {
                            "type": "postback",
                            "label": "查看更多地標",
                            "data": (
                                "action=more_landmarks"
                                f"&page={page + 1}"
                            ),
                        },
                    },
                ],
            },
        }

        bubbles.append(next_page_bubble)

    return {
        "type": "carousel",
        "contents": bubbles,
    }
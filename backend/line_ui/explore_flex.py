"""Build the WAYGO exploration category menu."""

from backend.config.poi_categories import POI_CATEGORIES


def build_explore_category_flex(
    latitude,
    longitude,
    trip_id=None,
    source=None,
    landmark_id=None,
    landmark_name=None,
    trip_name=None,
):

    """Build a category selection Flex Message."""
    buttons = []

    # Preserve the trip context when available.
    trip_data = f"&trip_id={trip_id}" if trip_id is not None else ""

    # Resolve the exploration source.
    if source is None:
        source = "trip" if trip_id is not None else "location"

     # Preserve the exploration source in postback data.
    source_data = f"&source={source}"

    if landmark_id is not None:
        source_data += f"&landmark_id={landmark_id}"

    # Prepare the display information.
    if source == "landmark":
        title = "地標周邊探索"
        subtitle = "EXPLORE AROUND LANDMARK"
        center_text = f"📍 搜尋中心：{landmark_name or '推薦地標'}"

    elif source == "trip":
        title = "行程新增景點"
        subtitle = "EXPLORE FOR YOUR TRIP"
        center_text = (
            f"🗓️ 行程：{trip_name or '目前行程'}\n"
            "📍 搜尋中心：自訂探索位置"
        )

    else:
        title = "探索景點"
        subtitle = "EXPLORE YOUR DESTINATION"
        center_text = "📍 搜尋中心：自訂探索位置"

    # Build category buttons from shared configuration.
    for key, config in POI_CATEGORIES.items():
        buttons.append({
            "type": "button",
            "style": "secondary",
            "height": "sm",
            "action": {
                "type": "postback",
                "label": config["label"],
                "data": (
                    f"action=explore_category"
                    f"&category={key}"
                    f"&lat={latitude}"
                    f"&lon={longitude}"
                    f"{trip_data}"
                    f"{source_data}"
                ),
            },
        })

    # Allow exploration without category filtering.
    buttons.append({
        "type": "button",
        "style": "primary",
        "color": "#244B40",
        "height": "sm",
        "action": {
            "type": "postback",
            "label": "查看全部景點",
            "data": (
                f"action=explore_category"
                f"&category=all"
                f"&lat={latitude}"
                f"&lon={longitude}"
                f"{trip_data}"
                f"{source_data}"
            ),
        },
    })

    return {
        "type": "bubble",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#244B40",
            "contents": [
                {
                    "type": "text",
                    "text": title,
                    "weight": "bold",
                    "size": "xl",
                    "color": "#FFFFFF",
                },
                {
                    "type": "text",
                    "text": subtitle,
                    "size": "xs",
                    "color": "#DCE9E2",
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
                    "text": "你想探索哪一類景點？",
                    "weight": "bold",
                    "wrap": True,
                },
                {
                    "type": "text",
                    "text": center_text,
                    "size": "sm",
                    "weight": "bold",
                    "color": "#244B40",
                    "wrap": True,
                },
                {
                    "type": "text",
                    "text": "搜尋指定地點周圍 3 公里內的景點",
                    "size": "sm",
                    "color": "#888888",
                    "wrap": True,
                },
                *buttons,
            ],
        },
    }
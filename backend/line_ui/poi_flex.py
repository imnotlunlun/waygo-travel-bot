
"""Build LINE Flex Message cards for WAYGO POIs."""


def build_poi_flex(
    pois,
    limit=12,
    more_data=None,
    trip_id=None,
    source_label=None,
):
    """Build a Flex Message carousel from POI records."""

    if not pois:
        return None

    bubbles = []

    # Build the optional exploration source label.
    source_contents = []

    if source_label:
        source_contents.append({
            "type": "text",
            "text": f"📍 {source_label}",
            "size": "xs",
            "color": "#244B40",
            "weight": "bold",
            "wrap": True,
        })

    # Preserve the trip context when available.
    trip_data = f"&trip_id={trip_id}" if trip_id is not None else ""

    # LINE Flex carousels support up to 12 bubbles.
    for poi in pois[:limit]:
        poi_id = poi["id"]
        poi_name = poi["name"]
        category = poi.get("category") or "景點"

        bubble = {
            "type": "bubble",
            "size": "mega",
            "body": {
                "type": "box",
                "layout": "vertical",
                "spacing": "md",
                "contents": [
                    *source_contents,
                    {
                        "type": "text",
                        "text": poi_name,
                        "weight": "bold",
                        "size": "xl",
                        "wrap": True,
                    },
                    {
                        "type": "text",
                        "text": f"景點編號：{poi_id}",
                        "size": "sm",
                        "color": "#888888",
                    },
                    {
                        "type": "text",
                        "text": f"分類：{category}",
                        "size": "sm",
                        "color": "#888888",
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
                        "color": "#31866A",
                        "action": {
                            "type": "postback",
                            "label": "加入行程",
                            "data": (
                                f"action=add_poi&poi_id={poi_id}"
                                f"{trip_data}"
                            ),
                            "displayText": (
                                f"加入景點：{poi_name[:30]}"
                            ),
                        },
                    }
                ],
            },
        }

        bubbles.append(bubble)

        # Add a pagination card when more POIs are available.
    if more_data:
        bubbles.append({
            "type": "bubble",
            "size": "mega",
            "body": {
                "type": "box",
                "layout": "vertical",
                "justifyContent": "center",
                "alignItems": "center",
                "contents": [
                    {
                        "type": "text",
                        "text": "探索更多景點",
                        "weight": "bold",
                        "size": "lg",
                        "align": "center",
                    },
                    {
                        "type": "text",
                        "text": "查看下一批附近景點",
                        "size": "sm",
                        "color": "#888888",
                        "align": "center",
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
                        "color": "#31866A",
                        "action": {
                            "type": "postback",
                            "label": "查看更多",
                            "data": more_data,
                        },
                    }
                ],
            },
        })

    return {
        "type": "carousel",
        "contents": bubbles,
    }

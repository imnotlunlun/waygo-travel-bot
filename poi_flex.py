
"""Build LINE Flex Message cards for WAYGO POIs."""


def build_poi_flex(pois):
    """Build a Flex Message carousel from POI records."""

    if not pois:
        return None

    bubbles = []

    # LINE Flex carousels support up to 12 bubbles.
    for poi in pois[:12]:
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

    return {
        "type": "carousel",
        "contents": bubbles,
    }

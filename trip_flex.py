
"""Build LINE Flex Message cards for WAYGO trips."""


def build_trip_flex(trips):
    """Build a Flex Message carousel from saved trips."""

    if not trips:
        return None

    status_labels = {
        "draft": "草稿",
        "planned": "已規劃",
        "completed": "已完成",
    }

    bubbles = []

    for trip in trips[:10]:
        trip_id = trip["id"]
        trip_name = trip["name"]

        status = status_labels.get(
            trip["status"],
            trip["status"],
        )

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
                        "text": trip_name,
                        "weight": "bold",
                        "size": "xl",
                        "wrap": True,
                    },
                    {
                        "type": "text",
                        "text": f"行程編號：{trip_id}",
                        "size": "sm",
                        "color": "#888888",
                    },
                    {
                        "type": "text",
                        "text": f"狀態：{status}",
                        "size": "sm",
                        "color": "#888888",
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
                            "label": "選擇此行程",
                            "data": (
                                f"action=select_trip&trip_id={trip_id}"
                            ),
                            "displayText": (
                                f"選擇行程：{trip_name[:30]}"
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


def build_trip_pois_flex(trip, selected_pois):
    """Build a Flex Message showing selected POIs for a trip."""

    trip_name = str(trip["name"])
    poi_count = len(selected_pois)

    poi_contents = []

    if selected_pois:
        for index, poi in enumerate(selected_pois, start=1):
            poi_contents.append(
                {
                    "type": "text",
                    "text": f"{index}. {poi['name']}",
                    "size": "md",
                    "wrap": True,
                    "margin": "md",
                }
            )
    else:
        poi_contents.append(
            {
                "type": "text",
                "text": "目前還沒有加入任何景點。",
                "size": "sm",
                "color": "#888888",
                "wrap": True,
            }
        )

    return {
        "type": "bubble",
        "size": "mega",
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                {
                    "type": "text",
                    "text": trip_name,
                    "weight": "bold",
                    "size": "xl",
                    "wrap": True,
                },
                {
                    "type": "text",
                    "text": f"已加入 {poi_count} 個景點",
                    "size": "sm",
                    "color": "#888888",
                },
                {
                    "type": "separator",
                    "margin": "md",
                },
                {
                    "type": "box",
                    "layout": "vertical",
                    "contents": poi_contents,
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
                    "color": "#31866A",
                    "action": {
                        "type": "message",
                        "label": "新增景點",
                        "text": "選擇景點",
                    },
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {
                        "type": "message",
                        "label": "查看路線",
                        "text": "查看路線",
                    },
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {
                        "type": "message",
                        "label": "我的行程",
                        "text": "我的行程",
                    },
                },
            ],
        },
    }

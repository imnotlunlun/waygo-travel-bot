
"""Build LINE Flex Message cards for WAYGO trips."""


def build_trip_flex(trips, offset=0, page_size=5):
    """Build a Flex Message carousel from saved trips."""

    if not trips:
        return None

    status_labels = {
        "draft": "草稿",
        "planned": "已規劃",
        "completed": "已完成",
    }

    bubbles = []

    for trip in trips[offset:offset + page_size]:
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
                "spacing": "sm",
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
                    },
                    {
                        "type": "button",
                        "style": "secondary",
                        "action": {
                            "type": "postback",
                            "label": "刪除行程",
                            "data": (
                                f"action=request_delete_trip&trip_id={trip_id}"
                            ),
                            "displayText": "刪除行程",
                        },
                    }
                ],
            },
        }

        bubbles.append(bubble)

            # Add a next-page card when more trips are available.
    next_offset = offset + page_size

    if next_offset < len(trips):
        bubbles.append(
            {
                "type": "bubble",
                "size": "mega",
                "body": {
                    "type": "box",
                    "layout": "vertical",
                    "justifyContent": "center",
                    "contents": [
                        {
                            "type": "text",
                            "text": "還有更多行程",
                            "weight": "bold",
                            "size": "lg",
                            "align": "center",
                        }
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
                                "data": f"action=more_trips&offset={next_offset}",
                            },
                        }
                    ],
                },
            }
        )

    return {
        "type": "carousel",
        "contents": bubbles,
    }


def build_delete_trip_confirm_flex(trip):
    """Build a confirmation card before deleting a trip."""

    trip_id = trip["id"]
    trip_name = str(trip["name"])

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
                    "text": "確定要刪除此行程嗎？",
                    "weight": "bold",
                    "size": "lg",
                    "wrap": True,
                },
                {
                    "type": "text",
                    "text": trip_name,
                    "size": "md",
                    "wrap": True,
                },
                {
                    "type": "text",
                    "text": "刪除後，行程景點與規劃路線將無法復原。",
                    "size": "sm",
                    "color": "#888888",
                    "wrap": True,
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
                    "style": "secondary",
                    "action": {
                        "type": "postback",
                        "label": "取消",
                        "data": "action=cancel_delete_trip",
                    },
                },
                {
                    "type": "button",
                    "style": "primary",
                    "color": "#31866A",
                    "action": {
                        "type": "postback",
                        "label": "確認刪除",
                        "data": (
                            f"action=confirm_delete_trip&trip_id={trip_id}"
                        ),
                    },
                },
            ],
        },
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
                        "text": "新增景點",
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

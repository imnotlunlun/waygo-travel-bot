"""Build LINE Flex Messages for walking route planning."""


def build_route_mode_flex(trip_id, trip_name, poi_count):
    """Display available route planning modes."""

    return {
        "type": "bubble",
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                {
                    "type": "text",
                    "text": "WAYGO 路線規劃",
                    "weight": "bold",
                    "size": "xl",
                    "color": "#168A56",
                },
                {
                    "type": "separator",
                },
                {
                    "type": "text",
                    "text": trip_name,
                    "weight": "bold",
                    "size": "lg",
                    "wrap": True,
                },
                {
                    "type": "text",
                    "text": f"已選擇 {poi_count} 個景點",
                    "size": "sm",
                    "color": "#666666",
                },
                {
                    "type": "text",
                    "text": "請選擇你的出發方式：",
                    "size": "sm",
                    "wrap": True,
                },
                {
                    "type": "text",
                    "text": "智慧最佳化",
                    "weight": "bold",
                    "size": "md",
                },
                {
                    "type": "text",
                    "text": "自動安排最佳起點、終點及景點順序。",
                    "size": "sm",
                    "color": "#666666",
                    "wrap": True,
                },
                {
                    "type": "button",
                    "style": "primary",
                    "color": "#168A56",
                    "action": {
                        "type": "postback",
                        "label": "自動規劃路線",
                        "data": (
                            f"action=plan_route"
                            f"&mode=flexible"
                            f"&trip_id={trip_id}"
                        ),
                    },
                },
                {
                    "type": "separator",
                },
                {
                    "type": "text",
                    "text": "指定出發位置",
                    "weight": "bold",
                    "size": "md",
                },
                {
                    "type": "text",
                    "text": "從目前位置、飯店或捷運站開始規劃。",
                    "size": "sm",
                    "color": "#666666",
                    "wrap": True,
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {
                        "type": "postback",
                        "label": "設定出發位置",
                        "data": (
                            f"action=plan_route"
                            f"&mode=fixed"
                            f"&trip_id={trip_id}"
                        ),
                    },
                },
            ],
        },
    }
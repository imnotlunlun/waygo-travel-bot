from backend.line_ui.time_formatter import format_duration

def build_route_result_message(result, trip_name, map_url):
    """Build the detailed walking itinerary message."""

    # Build the detailed walking itinerary.
    route_lines = []
    poi_number = 1

    for index, location in enumerate(
        result["ordered_locations"]
    ):
        # Display the walking segment before each stop.
        if index > 0:
            distance = location["distance_from_previous_km"]
            walking_minutes = location[
                "walking_minutes_from_previous"
            ]

            route_lines.append(
                f"    ↓\n"
                f"    🚶 步行 {format_duration(walking_minutes)}\n"
                f"    📏 距離 {distance:.2f} km\n"
                f"    ↓"
            )

        # Display the external starting location.
        if location["id"] is None:
            route_lines.append(
                f"🚩 起點：{location['name']}"
            )

        # Display the POI and its estimated visit duration.
        else:
            route_lines.append(
                f"{poi_number}. {location['name']}\n"
                f"🕒 預估停留："
                f"{format_duration(location['visit_duration_minutes'])}"
            )
            poi_number += 1

    # Build the final itinerary summary.
    message_text = (
        f"🗺️ WAYGO 路線規劃完成！\n\n"
        f"📋 {trip_name}\n\n"
        "📍 建議旅遊行程\n\n"
        + "\n\n".join(route_lines)
        + "\n\n"
        "━━━━━━━━━━━━━━\n"
        "📊 行程總計\n\n"
        f"📍 旅遊景點：{poi_number - 1} 個\n"
        f"📏 總步行距離："
        f"{result['total_walking_distance_km']:.2f} km\n"
        f"🚶 總步行時間："
        f"{format_duration(result['total_walking_minutes'])}\n"
        f"🕒 總停留時間："
        f"{format_duration(result['total_visit_minutes'])}\n"
        f"⏱️ 預估總旅遊時間："
        f"{format_duration(result['total_trip_minutes'])}\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "ℹ️ 步行時間以時速 3.5 km 估算。\n"
        "景點停留時間依景點類型預估，"
        "不包含額外休息及排隊時間。\n\n"
        "🗺️ 查看 WAYGO 互動地圖：\n"
        f"{map_url}"
    )

    return message_text
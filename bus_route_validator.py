
"""Validate boarding and alighting order on a bus subroute."""


def can_take_bus(route, boarding_stop, alighting_stop):
    """Check whether a subroute visits the stops in the correct order."""

    stops = route.get("Stops", [])

    ordered_stops = sorted(
        stops,
        key=lambda stop: stop.get("StopSequence", 0),
    )

    stop_names = [
        stop.get("StopName", {}).get("Zh_tw")
        for stop in ordered_stops
    ]

    for boarding_index, stop_name in enumerate(stop_names):
        if stop_name != boarding_stop:
            continue

        for next_stop in stop_names[boarding_index + 1:]:
            if next_stop == alighting_stop:
                return True

    return False


if __name__ == "__main__":
    # Sample route based on the observed TDX stop sequences.
    normal_route = {
        "Stops": [
            {
                "StopSequence": 1,
                "StopName": {"Zh_tw": "捷運淡水站"},
            },
            {
                "StopSequence": 2,
                "StopName": {"Zh_tw": "小白宮(淡水分局)"},
            },
            {
                "StopSequence": 3,
                "StopName": {"Zh_tw": "情人橋"},
            },
        ]
    }

    short_route = {
        "Stops": [
            {
                "StopSequence": 1,
                "StopName": {"Zh_tw": "捷運淡水站"},
            },
            {
                "StopSequence": 2,
                "StopName": {"Zh_tw": "小白宮(淡水分局)"},
            },
            {
                "StopSequence": 3,
                "StopName": {"Zh_tw": "淡海"},
            },
        ]
    }

    print(
        "Normal route to Lovers Bridge:",
        can_take_bus(
            normal_route,
            "捷運淡水站",
            "情人橋",
        ),
    )

    print(
        "Short route to Lovers Bridge:",
        can_take_bus(
            short_route,
            "捷運淡水站",
            "情人橋",
        ),
    )

    print(
        "Reverse direction on normal route:",
        can_take_bus(
            normal_route,
            "情人橋",
            "捷運淡水站",
        ),
    )

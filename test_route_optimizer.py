
"""Test walking route optimization with Tamsui attractions."""

from route_optimizer import optimize_walking_route


start = {
    "name": "淡水捷運站",
    "latitude": 25.1677,
    "longitude": 121.4457,
}

# Approximate coordinates for initial testing.
pois = [
    {
        "name": "淡水老街",
        "latitude": 25.1695,
        "longitude": 121.4405,
    },
    {
        "name": "淡水紅毛城",
        "latitude": 25.1754,
        "longitude": 121.4329,
    },
    {
        "name": "淡水小白宮",
        "latitude": 25.1736,
        "longitude": 121.4353,
    },
    {
        "name": "淡水海關碼頭",
        "latitude": 25.1730,
        "longitude": 121.4297,
    },
]

result = optimize_walking_route(start, pois)

print("WAYGO Tamsui Walking Route")
print("Start:", start["name"])

for index, poi in enumerate(result["ordered_pois"], start=1):
    print(f"{index}. {poi['name']}")

print("Total walking minutes:", result["total_walking_minutes"])


"""Inspect Red 26 bus route records from TDX."""

import os

import requests
from dotenv import load_dotenv


load_dotenv()

TOKEN_URL = (
    "https://tdx.transportdata.tw/auth/"
    "realms/TDXConnect/protocol/openid-connect/token"
)

STOPS_URL = (
    "https://tdx.transportdata.tw/api/basic/v2/"
    "Bus/StopOfRoute/City/NewTaipei"
)

ROUTE_UID = "NWT16619"


def get_access_token():
    """Request a TDX access token."""

    response = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": os.getenv("TDX_CLIENT_ID"),
            "client_secret": os.getenv("TDX_CLIENT_SECRET"),
        },
        timeout=30,
    )

    response.raise_for_status()

    return response.json()["access_token"]


def test_bus_stops():
    """Inspect route variants and ordered stops for Red 26."""

    token = get_access_token()

    response = requests.get(
        STOPS_URL,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
        },
        params={
            "$filter": f"RouteUID eq '{ROUTE_UID}'",
            "$format": "JSON",
        },
        timeout=30,
    )

    print("HTTP status:", response.status_code)

    response.raise_for_status()

    route_records = response.json()

    print("Route records:", len(route_records))

    for index, route in enumerate(route_records, start=1):
        direction = route.get("Direction")
        stops = route.get("Stops", [])

        print(f"\n--- Route record {index} ---")
        print("Route UID:", route.get("RouteUID"))
        print("SubRoute UID:", route.get("SubRouteUID"))
        print("SubRoute ID:", route.get("SubRouteID"))
        print("SubRoute Name:", route.get("SubRouteName"))
        print("Direction:", direction)
        print("Operator IDs:", route.get("Operators"))
        print("Stop count:", len(stops))

        ordered_stops = sorted(
            stops,
            key=lambda stop: stop.get("StopSequence", 0),
        )

        if ordered_stops:
            first_stop = ordered_stops[0]
            last_stop = ordered_stops[-1]

            print(
                "First stop:",
                first_stop.get("StopName", {}).get("Zh_tw"),
            )

            print(
                "Last stop:",
                last_stop.get("StopName", {}).get("Zh_tw"),
            )


if __name__ == "__main__":
    try:
        test_bus_stops()

    except requests.RequestException as error:
        print("TDX request failed.")
        print("Error type:", type(error).__name__)

        if error.response is not None:
            print("HTTP status:", error.response.status_code)
            print("Response:", error.response.text[:500])

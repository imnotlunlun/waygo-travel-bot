
"""Validate real Red 26 bus subroutes using TDX data."""

import os

import requests
from dotenv import load_dotenv

from bus_route_validator import can_take_bus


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

BOARDING_STOP = "捷運淡水站"
ALIGHTING_STOP = "情人橋"


def get_access_token():
    """Request an access token from TDX."""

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


def get_bus_subroutes(token):
    """Fetch Red 26 stop sequences from TDX."""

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
    return response.json()


def main():
    """Check whether each subroute supports the requested journey."""

    token = get_access_token()
    routes = get_bus_subroutes(token)

    print("Total route records:", len(routes))
    print("Boarding stop:", BOARDING_STOP)
    print("Alighting stop:", ALIGHTING_STOP)

    valid_count = 0

    for index, route in enumerate(routes, start=1):
        name = route.get("SubRouteName", {}).get(
            "Zh_tw", "Unknown"
        )

        direction = route.get("Direction")
        subroute_uid = route.get("SubRouteUID")

        valid = can_take_bus(
            route,
            BOARDING_STOP,
            ALIGHTING_STOP,
        )

        if valid:
            valid_count += 1

        print(f"\nRecord {index}")
        print("Subroute:", name)
        print("SubRoute UID:", subroute_uid)
        print("Direction:", direction)
        print("Can take bus:", valid)

    print("\nValid route records:", valid_count)


if __name__ == "__main__":
    try:
        main()

    except requests.RequestException as error:
        print("TDX request failed.")
        print("Error type:", type(error).__name__)

        if error.response is not None:
            print("HTTP status:", error.response.status_code)
            print("Response:", error.response.text[:500])

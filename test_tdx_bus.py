
"""Test fetching New Taipei City bus routes from TDX."""

import os

import requests
from dotenv import load_dotenv


load_dotenv()

TOKEN_URL = (
    "https://tdx.transportdata.tw/auth/"
    "realms/TDXConnect/protocol/openid-connect/token"
)

BUS_URL = (
    "https://tdx.transportdata.tw/api/basic/v2/"
    "Bus/Route/City/NewTaipei"
)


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


def test_bus_routes():
    """Fetch a small sample of New Taipei City bus routes."""

    token = get_access_token()

    response = requests.get(
        BUS_URL,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
        },
        params={
            "$top": 5,
            "$format": "JSON",
        },
        timeout=30,
    )

    print("HTTP status:", response.status_code)
    response.raise_for_status()

    routes = response.json()

    print("Routes returned:", len(routes))

    for route in routes:
        route_name = route.get("RouteName", {})
        print(
            "Route:",
            route_name.get("Zh_tw", "Unknown"),
        )


if __name__ == "__main__":
    try:
        test_bus_routes()
    except requests.RequestException as error:
        print("TDX bus request failed.")
        print("Error type:", type(error).__name__)
        if error.response is not None:
            print("HTTP status:", error.response.status_code)

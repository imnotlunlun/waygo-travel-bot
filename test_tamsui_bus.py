
"""Search for Tamsui bus routes using the TDX API."""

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


def test_tamsui_bus():
    """Find bus routes whose names contain Red 26."""

    token = get_access_token()

    response = requests.get(
        BUS_URL,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
        },
        params={
            "$filter": "contains(RouteName/Zh_tw,'紅26')",
            "$top": 20,
            "$format": "JSON",
        },
        timeout=30,
    )

    print("HTTP status:", response.status_code)

    response.raise_for_status()

    routes = response.json()

    print("Matching routes:", len(routes))

    for route in routes:
        name = route.get("RouteName", {}).get(
            "Zh_tw", "Unknown"
        )

        print("Route:", name)
        print("Route UID:", route.get("RouteUID"))
        print("---")


if __name__ == "__main__":
    try:
        test_tamsui_bus()

    except requests.RequestException as error:
        print("TDX request failed.")
        print("Error type:", type(error).__name__)

        if error.response is not None:
            print("HTTP status:", error.response.status_code)
            print("Response:", error.response.text[:500])

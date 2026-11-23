
"""Inspect Red 26 bus ETA records from TDX."""

import os
import json

import requests
from dotenv import load_dotenv


load_dotenv()

TOKEN_URL = (
    "https://tdx.transportdata.tw/auth/"
    "realms/TDXConnect/protocol/openid-connect/token"
)

ETA_URL = (
    "https://tdx.transportdata.tw/api/basic/v2/"
    "Bus/EstimatedTimeOfArrival/City/NewTaipei"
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


def main():
    """Inspect ETA records for Tamsui MRT Station."""

    token = get_access_token()

    response = requests.get(
        ETA_URL,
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

    records = response.json()

    print("Total ETA records:", len(records))

    matching_records = [
        record
        for record in records
        if record.get("StopName", {}).get("Zh_tw")
        == "捷運淡水站"
    ]

    print(
        "Tamsui MRT records:",
        len(matching_records),
    )

    for index, record in enumerate(
        matching_records, start=1
    ):
        print(f"\n--- ETA record {index} ---")

        print(
            json.dumps(
                record,
                ensure_ascii=False,
                indent=2,
            )
        )


if __name__ == "__main__":
    try:
        main()

    except requests.RequestException as error:
        print("TDX request failed.")
        print("Error type:", type(error).__name__)

        if error.response is not None:
            print("HTTP status:", error.response.status_code)
            print("Response:", error.response.text[:500])

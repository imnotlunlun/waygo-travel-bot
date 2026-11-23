
"""Test TDX API authentication using environment credentials."""

import os

import requests
from dotenv import load_dotenv


load_dotenv()

CLIENT_ID = os.getenv("TDX_CLIENT_ID")
CLIENT_SECRET = os.getenv("TDX_CLIENT_SECRET")

TOKEN_URL = (
    "https://tdx.transportdata.tw/auth/"
    "realms/TDXConnect/protocol/openid-connect/token"
)


def test_tdx_auth():
    """Request an access token without exposing credentials."""

    if not CLIENT_ID or not CLIENT_SECRET:
        print("ERROR: TDX credentials are missing in .env")
        return

    payload = {
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }

    try:
        response = requests.post(
            TOKEN_URL,
            data=payload,
            timeout=30,
        )

        response.raise_for_status()
        data = response.json()

        if not data.get("access_token"):
            print("ERROR: Access token was not returned.")
            return

        print("TDX authentication successful!")
        print("Token type:", data.get("token_type"))
        print("Expires in:", data.get("expires_in"), "seconds")

    except requests.RequestException as error:
        print("TDX authentication failed.")
        print("Error type:", type(error).__name__)
        print("HTTP status:", (
            error.response.status_code
            if error.response is not None
            else "N/A"
        ))


if __name__ == "__main__":
    test_tdx_auth()

import requests

# Overpass API endpoint
OVERPASS_URL = "https://overpass.nchc.org.tw/api/interpreter"

# Small query to test API connectivity
query = """
[out:json][timeout:15];
node(around:500,25.1710,121.4430);
out 5;
"""

try:
    response = requests.get(
        OVERPASS_URL,
        params={"data": query},
        headers={
            "User-Agent": "WAYGO-Student-Project/1.0",
            "Accept": "application/json"
        },
        timeout=30
    )

    print("HTTP Status:", response.status_code)

    response.raise_for_status()

    data = response.json()

    print("API connection successful!")
    print("Total returned elements:", len(data.get("elements", [])))

except requests.exceptions.RequestException as error:
    print("API request failed:", error)

    if "response" in locals():
        print("Response preview:", response.text[:500])
import requests


OVERPASS_URL = "https://overpass-api.de/api/interpreter"
REQUEST_TIMEOUT = 120


def fetch_overpass_data(query):
    """Fetch structured geographic data from Overpass API."""

    headers = {
        "User-Agent": "WAYGO-TravelPlanner/1.0",
        "Accept": "application/json",
    }

    response = requests.post(
        OVERPASS_URL,
        data={"data": query},
        headers=headers,
        timeout=REQUEST_TIMEOUT,
    )

    if not response.ok:
        print("HTTP status:", response.status_code)
        print("API response:", response.text[:1500])

    response.raise_for_status()

    return response.json()

def build_district_query(city, district):
    """Build an Overpass query for attractions in a district."""

    return f"""
    [out:json][timeout:90];

    area["boundary"="administrative"]
        ["name"="{city}"]->.city;

    relation(area.city)
        ["boundary"="administrative"]
        ["name"="{district}"];

    map_to_area->.district;

    (
        nwr["tourism"~"^(attraction|museum|gallery|artwork)$"]
            (area.district);

        nwr["amenity"~"^(restaurant|cafe)$"]
            (area.district);

        nwr["cuisine"~"(^|;)bubble_tea(;|$)"]
            (area.district);

        nwr["shop"~"^(mall|department_store)$"]
            (area.district);

        nwr["leisure"="park"]
            (area.district);

        nwr["historic"="monument"]
            (area.district);
    );

    out center;
    """

def convert_to_geojson(data):
    """Convert Overpass elements into GeoJSON point features."""

    if data.get("remark"):
        raise ValueError(data["remark"])

    features = []

    for element in data["elements"]:
        tags = element.get("tags", {})

        # Use node coordinates or the center of a way/relation.
        coordinates = (
            element
            if element["type"] == "node"
            else element.get("center", {})
        )

        latitude = coordinates.get("lat")
        longitude = coordinates.get("lon")

        if latitude is None or longitude is None:
            continue

        osm_id = f"{element['type']}/{element['id']}"

        features.append({
            "type": "Feature",
            "id": osm_id,
            "properties": {
                **tags,
                "@id": osm_id,
            },
            "geometry": {
                "type": "Point",
                "coordinates": [longitude, latitude],
            },
        })

    return {
        "type": "FeatureCollection",
        "features": features,
    }
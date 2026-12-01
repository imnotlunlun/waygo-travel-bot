# Allowed OSM tags for travel-related POIs.
ALLOWED_POI_TAGS = {
    "tourism": {
        "attraction",
        "museum",
        "gallery",
        "artwork",
        "viewpoint",
        "zoo",
        "theme_park",
    },
    "amenity": {
        "restaurant",
        "cafe",
        "marketplace",
    },
    "shop": {
        "mall",
        "department_store",
    },
    "leisure": {
        "park",
        "garden",
    },
    "historic": {
        "monument",
        "memorial",
        "castle",
    },
}


# Exclude facilities unrelated to general travel recommendations.
EXCLUDED_POI_TAGS = {
    "amenity": {
        "pharmacy",
        "fuel",
        "bank",
        "atm",
        "hospital",
        "clinic",
        "parking",
    },
    "shop": {
        "chemist",
        "convenience",
        "car_repair",
        "hairdresser",
        "beauty",
    },
}


def get_travel_poi_category(tags):
    """Return a valid travel category or None."""

    # Exclusion rules take priority.
    for key, values in EXCLUDED_POI_TAGS.items():
        if tags.get(key) in values:
            return None

    # Detect bubble tea shops.
    cuisines = {
        value.strip()
        for value in tags.get("cuisine", "").lower().split(";")
    }

    if "bubble_tea" in cuisines:
        return "bubble_tea"

    # Only return categories included in the whitelist.
    for key in (
        "tourism",
        "amenity",
        "shop",
        "historic",
        "leisure",
    ):
        value = tags.get(key)

        if value in ALLOWED_POI_TAGS.get(key, set()):
            return value

    return None


def is_travel_poi(tags):
    """Check whether an OSM object is suitable for travel discovery."""

    return get_travel_poi_category(tags) is not None

    return False
# Categories excluded from general travel recommendations.
EXCLUDED_CATEGORIES = {
    "artwork",
}

# Places with restricted public access.
EXCLUDED_ACCESS = {
    "private",
    "no",
}

# Additional non-travel facility tags.
EXCLUDED_QUALITY_TAGS = {
    "amenity": {
        "grave_yard",
    },
    "shop": {
        "supermarket",
        "watches",
    },
    "landuse": {
        "cemetery",
    },
}

# Known unsuitable names found during data inspection.
EXCLUDED_NAME_KEYWORDS = (
    "全聯福利中心",
)


def get_poi_rejection_reason(tags, category, name):
    """Return a rejection reason or None for an accepted POI."""

    if category in EXCLUDED_CATEGORIES:
        return "excluded_category"

    if tags.get("access") in EXCLUDED_ACCESS:
        return "restricted_access"

    for key, values in EXCLUDED_QUALITY_TAGS.items():
        if tags.get(key) in values:
            return "unsuitable_facility"

    if any(
        keyword in name
        for keyword in EXCLUDED_NAME_KEYWORDS
    ):
        return "excluded_name"

    return None
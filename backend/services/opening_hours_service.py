from backend.config.estimated_opening_hours import (
    ESTIMATED_OPENING_HOURS,
)


def resolve_opening_hours(name, category, opening_hours=None):
    """Resolve opening hours without modifying stored POI data."""

    # Prioritize existing opening hours.
    if opening_hours and opening_hours.strip():
        return {
            "opening_hours": opening_hours.strip(),
            "opening_hours_source": "osm",
        }

    # Match estimated hours by category and brand name.
    normalized_name = (name or "").strip().casefold()
    brand_rules = ESTIMATED_OPENING_HOURS.get(category, {})

    for brand, estimated_hours in brand_rules.items():
        if brand.casefold() in normalized_name:
            return {
                "opening_hours": estimated_hours,
                "opening_hours_source": "estimated",
            }

    # Keep unknown opening hours explicitly unavailable.
    return {
        "opening_hours": None,
        "opening_hours_source": "unknown",
    }
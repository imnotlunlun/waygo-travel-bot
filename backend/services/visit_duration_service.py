"""Calculate estimated POI visit durations for WAYGO."""

from backend.config.visit_durations import (
    DEFAULT_VISIT_DURATIONS,
    DEFAULT_VISIT_DURATION,
)


def get_visit_duration(category):
    """Return the estimated visit duration in minutes."""

    return DEFAULT_VISIT_DURATIONS.get(
        category,
        DEFAULT_VISIT_DURATION,
    )


def calculate_total_visit_minutes(locations):
    """Calculate total visit time, excluding external start locations."""

    return sum(
        location.get("visit_duration_minutes")
        if location.get("visit_duration_minutes") is not None
        else get_visit_duration(location.get("category"))
        for location in locations
        if location.get("id") is not None
    )
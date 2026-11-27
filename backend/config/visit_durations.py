"""Default POI visit duration configuration for WAYGO."""

# Default visit durations by POI category, in minutes.
DEFAULT_VISIT_DURATIONS = {
    "cafe": 60,
    "bubble_tea": 10,
    "mall": 120,
    "department_store": 120,
    "restaurant": 60,
    "museum": 90,
    "gallery": 90,
    "park": 45,
    "attraction": 30,
    "monument": 45,
}

# Fallback duration for unknown or missing categories.
DEFAULT_VISIT_DURATION = 30
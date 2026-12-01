"""Shared POI category configuration for WAYGO."""

# Map user-facing categories to OSM categories.
POI_CATEGORIES = {
    "cafe": {
        "label": "咖啡廳",
        "categories": ["cafe"],
    },
    "bubble_tea": {
        "label": "手搖飲料",
        "categories": ["bubble_tea"],
    },
    "shopping": {
        "label": "購物百貨",
        "categories": ["mall", "department_store", "marketplace"],
    },
    "food": {
        "label": "美食餐廳",
        "categories": ["restaurant"],
    },
    "culture": {
        "label": "博物館・藝文",
        "categories": ["museum", "gallery",  "memorial"],
    },
    "nature": {
        "label": "自然休閒",
        "categories": ["park", "garden", "viewpoint"],
    },
    "sightseeing": {
        "label": "觀光景點",
        "categories": ["attraction", "monument", "monument", "zoo", "theme_park"],
    },
}
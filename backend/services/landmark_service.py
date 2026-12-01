"""Load curated landmark data for WAYGO."""

from backend.config.landmark_config import RECOMMENDED_LANDMARKS
from backend.repositories.poi_repository import get_pois_by_ids


def get_recommended_landmarks():
    """Load recommended landmarks from the POI database."""

    # Fetch only the configured landmark POIs.
    poi_ids = [
        config["poi_id"]
        for config in RECOMMENDED_LANDMARKS
    ]

    pois = get_pois_by_ids(poi_ids)
    poi_lookup = {poi["id"]: poi for poi in pois}

    landmarks = []

    # Preserve the configured landmark order.
    for config in RECOMMENDED_LANDMARKS:
        poi = poi_lookup.get(config["poi_id"])

        if poi is None:
            continue

        landmarks.append({
            **poi,
            "display_name": config.get("display_name", poi["name"]),
            "city": config.get("city", ""),
            "district": config.get("district", ""),
            "description": config["description"],
        })

    return landmarks
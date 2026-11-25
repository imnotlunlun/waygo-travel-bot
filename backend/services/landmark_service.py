"""Load curated landmark data for WAYGO."""

from backend.config.landmark_config import RECOMMENDED_LANDMARKS
from backend.repositories.poi_repository import get_all_pois


def get_recommended_landmarks():
    """Load recommended landmarks from the POI database."""

    # Index existing POIs by their database IDs.
    pois = get_all_pois()
    poi_lookup = {poi["id"]: poi for poi in pois}

    landmarks = []

    # Preserve the configured landmark order.
    for config in RECOMMENDED_LANDMARKS:
        poi = poi_lookup.get(config["poi_id"])

        if poi is None:
            continue

        landmarks.append({
            **poi,
            "description": config["description"],
        })

    return landmarks
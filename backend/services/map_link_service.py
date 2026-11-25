
"""Generate and validate temporary WAYGO map access tokens."""

import os

from dotenv import load_dotenv
from itsdangerous import URLSafeTimedSerializer

load_dotenv()

MAP_TOKEN_SALT = "waygo-map-access-v1"
MAP_TOKEN_MAX_AGE = 24 * 60 * 60


def get_map_serializer():
    """Create a serializer using the application's secret key."""
    secret_key = os.environ["MAP_LINK_SECRET_KEY"]
    return URLSafeTimedSerializer(secret_key)


def generate_map_token(trip_id, user_id):
    """Generate a signed token for a specific trip and user."""
    serializer = get_map_serializer()

    return serializer.dumps(
        {
            "trip_id": trip_id,
            "user_id": user_id,
        },
        salt=MAP_TOKEN_SALT,
    )


def verify_map_token(token):
    """Verify the token signature and expiration."""
    serializer = get_map_serializer()

    return serializer.loads(
        token,
        salt=MAP_TOKEN_SALT,
        max_age=MAP_TOKEN_MAX_AGE,
    )

from flask import Blueprint, current_app, render_template


# Register map-related routes independently.
map_bp = Blueprint("map", __name__)


@map_bp.route("/api/trips/<int:trip_id>/itinerary", methods=["GET"])
def get_map_trip_itinerary(trip_id):
    """Return the authorized saved itinerary for the map."""
    from flask import jsonify, request
    from backend.repositories.itinerary_repository import get_current_itinerary
    from backend.services.opening_hours_service import resolve_opening_hours

    current_app.logger.warning(
        "Map API request remote_addr=%s",
        request.remote_addr,
    )

    # Require a valid, time-limited map access token.
    from itsdangerous import BadSignature, SignatureExpired
    from backend.services.map_link_service import verify_map_token

    token = request.args.get("token", "")

    try:
        token_data = verify_map_token(token)
    except SignatureExpired:
        return jsonify({"error": "Map link expired"}), 403
    except BadSignature:
        return jsonify({"error": "Invalid map link"}), 403

    if token_data.get("trip_id") != trip_id:
        return jsonify({"error": "Trip mismatch"}), 403

    # Verify that the token user owns this trip.
    from backend.repositories.itinerary_repository import get_database_connection

    token_user_id = token_data.get("user_id")

    with get_database_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT 1
                FROM trips
                WHERE id = %s AND user_id = %s
                """,
                (trip_id, token_user_id),
            )
            owns_trip = cursor.fetchone() is not None

    if not owns_trip:
        return jsonify({"error": "Access denied"}), 403

    itinerary = get_current_itinerary(trip_id)

    if itinerary is None:
        return jsonify({"error": "No saved itinerary found"}), 404

    # Resolve opening hours for map display only.
    for location in itinerary["ordered_locations"]:

        # Skip the external starting location.
        if location["id"] is None:
            continue

        hours_info = resolve_opening_hours(
            name=location.get("name"),
            category=location.get("category"),
            opening_hours=location.get("opening_hours"),
        )

        location.update(hours_info)

    return jsonify(itinerary)


@map_bp.route("/map", methods=["GET"])
def show_map():
    """Display the WAYGO interactive map."""
    return render_template("map.html")
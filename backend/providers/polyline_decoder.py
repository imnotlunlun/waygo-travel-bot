"""Decode Valhalla encoded route geometry."""


def decode_polyline(encoded_shape, precision=6):
    """Decode an encoded polyline into latitude-longitude pairs."""

    if not encoded_shape:
        raise ValueError("Encoded shape cannot be empty.")

    coordinates = []
    index = 0
    latitude = 0
    longitude = 0
    factor = 10 ** precision

    def decode_value():
        nonlocal index

        result = 0
        shift = 0

        while True:
            if index >= len(encoded_shape):
                raise ValueError("Invalid encoded polyline.")

            value = ord(encoded_shape[index]) - 63
            index += 1

            if not 0 <= value <= 63:
                raise ValueError("Invalid polyline character.")

            result |= (value & 0x1F) << shift
            shift += 5

            if value < 0x20:
                break

        return ~(result >> 1) if result & 1 else result >> 1

    while index < len(encoded_shape):
        # Decode cumulative latitude and longitude differences.
        latitude += decode_value()
        longitude += decode_value()

        lat = latitude / factor
        lon = longitude / factor

        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("Invalid decoded coordinates.")

        coordinates.append([lat, lon])

    return coordinates
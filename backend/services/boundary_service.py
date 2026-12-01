import json
from pathlib import Path

from shapely.geometry import Point, shape
from shapely.ops import unary_union
from shapely.prepared import prep


BASE_DIR = Path(__file__).resolve().parents[2]

BOUNDARY_FILE = (
    BASE_DIR / "data" / "boundaries" / "taipei_new_taipei.geojson"
)


class BoundaryService:
    """Check whether coordinates are within the supported travel area."""

    def __init__(self, boundary_file=BOUNDARY_FILE):
        with Path(boundary_file).open(
            "r", encoding="utf-8"
        ) as file:
            data = json.load(file)

        geometries = [
            shape(feature["geometry"])
            for feature in data["features"]
        ]

        if not geometries:
            raise ValueError("No boundary geometries found.")

        # Combine city boundaries into one supported area.
        self.geometry = unary_union(geometries)

        if self.geometry.is_empty or not self.geometry.is_valid:
            raise ValueError("Invalid combined boundary geometry.")

        self.bounds = self.geometry.bounds

        # Prepare geometry for repeated spatial checks.
        self.prepared_geometry = prep(self.geometry)

    def contains_location(self, latitude, longitude):
        """Check whether a location is inside or on the boundary."""

        min_lon, min_lat, max_lon, max_lat = self.bounds

        # Quickly reject locations outside the bounding box.
        if not (
            min_lat <= latitude <= max_lat
            and min_lon <= longitude <= max_lon
        ):
            return False

        # Perform an exact polygon-based check.
        point = Point(longitude, latitude)

        return self.prepared_geometry.covers(point)
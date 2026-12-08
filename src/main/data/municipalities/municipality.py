from __future__ import annotations

from shapely import Point
from shapely.geometry import Polygon, MultiPolygon


class Municipality:

    def __init__(
        self,
        code: str,
        name: str,
        polygons: Polygon | MultiPolygon,
        center: Point,
    ):
        self.code = code
        self.name = name
        self.polygons = polygons
        self.center = center

    def contains_point(self, lat: float, lon: float) -> bool:
        point = Point(lon, lat)
        return self.polygons.contains(point)
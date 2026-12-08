from __future__ import annotations

from math import floor, nan

from shapely import Point
from shapely.geometry import Polygon, MultiPolygon
from pyproj import Geod
from shapely.geometry.polygon import orient

from math import ceil

import numpy as np
from pyproj import Transformer
from shapely import Point, contains_xy
from shapely.geometry import Polygon
from shapely.ops import transform
from src.main import settings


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
        self.points = self.__get_distributed_points()

    def __get_distributed_points(self) -> list[Point]:
        points = []

        if isinstance(self.polygons, Polygon):
            points.extend(self.__get_distributed_points_in_polygon(self.polygons))
        elif isinstance(self.polygons, MultiPolygon):
            for polygon in self.polygons.geoms:
                points.extend(self.__get_distributed_points_in_polygon(polygon))

        return points

    def __get_polygon_area_in_square_km(self, polygon: Polygon) -> float:
        # Conversion is needed to work with square KMs
        # (otherwise the constant is pretty hard to interpret)
        geod = Geod(ellps="WGS84")
        area_m2, _ = geod.geometry_area_perimeter(orient(polygon))
        return abs(area_m2) / 1_000_000

    def __get_distributed_points_in_polygon(self, polygon: Polygon) -> list[Point]:
        """
        Uses Farthest Point Sampling to sample points within a polygon

        :param polygon: The polygon to sample points in
        :return: A list of points inside the polygon, may be empty if polygon is too small
        """
        if polygon.is_empty or polygon.area == 0:
            return []

        point_count = ceil(settings.MUNICIPALITY_POINTS_PER_SQUARED_KM * self.__get_polygon_area_in_square_km(polygon))
        point_count = max(settings.MUNICIPALITY_MIN_POINTS_PER_POLYGON, point_count)

        if point_count <= 0:
            return []

        rng = np.random.default_rng(seed=settings.MUNICIPALITY_RANDOM_POINTS_SAMPLING_SEED)

        # Convert longitude/latitude to metres (works more easily and is fine enough at municipality level)
        to_rd = Transformer.from_crs("EPSG:4326", "EPSG:28992", always_xy=True)
        to_wgs84 = Transformer.from_crs("EPSG:28992", "EPSG:4326", always_xy=True)

        projected = transform(to_rd.transform, polygon)
        buffered = projected.buffer(-settings.MUNICIPALITY_RANDOM_POINTS_SAMPLING_BUFFER_ZONE_METERS)

        if buffered.is_empty:
            return []

        # Generate random candidates inside the polygon
        candidate_count = max(1000, point_count * settings.MUNICIPALITY_RANDOM_POINTS_SAMPLING_FACTOR)
        min_x, min_y, max_x, max_y = buffered.bounds

        candidates = np.empty((0, 2))

        while len(candidates) < candidate_count:
            batch = rng.uniform(
                low=[min_x, min_y],
                high=[max_x, max_y],
                size=(candidate_count, 2),
            )

            inside = contains_xy(
                buffered, batch[:, 0], batch[:, 1]
            )

            candidates = np.concatenate(
                (candidates, batch[inside])
            )

        candidates = candidates[:candidate_count]

        # Randomly select an initial point
        first = candidates[rng.integers(len(candidates))]
        selected = [first]

        # Track distance to the nearest selected point
        distances = np.sum((candidates - first) ** 2, axis=1)

        # Repeatedly select the furthest candidate from previously selected points
        for _ in range(point_count - 1):
            next_point = candidates[np.argmax(distances)]
            selected.append(next_point)

            new_distances = np.sum(
                (candidates - next_point) ** 2,
                axis=1,
            )

            distances = np.minimum(distances, new_distances)

        # Convert back to longitude/latitude.
        return [
            Point(*to_wgs84.transform(x, y))
            for x, y in selected
        ]

    def contains_point(self, lat: float, lon: float) -> bool:
        point = Point(lon, lat)
        return self.polygons.contains(point)
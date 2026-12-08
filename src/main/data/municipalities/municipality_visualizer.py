from math import cos, radians

from shapely import Polygon, Point, MultiPoint

from src.main.data.municipalities.municipality import Municipality
import matplotlib.pyplot as plt

class MunicipalityVisualizer:

    def __init__(
            self,
            municipality: Municipality,
    ):
        self.municipality = municipality

    def __get_distributed_points_centroid(self) -> Point:
        return MultiPoint(self.municipality.points).centroid

    def visualize(self):
        fig, ax = plt.subplots(figsize=(10, 10))
        ax.set_aspect(1 / cos(radians(self.municipality.center.y)))

        polygons = (
            [self.municipality.polygons]
            if isinstance(self.municipality.polygons, Polygon)
            else self.municipality.polygons.geoms
        )

        for polygon in polygons:
            x, y = polygon.exterior.xy
            ax.fill(x, y, color="lightblue", alpha=0.4)
            ax.plot(x, y, color="steelblue", linewidth=1)

            for interior in polygon.interiors:
                x, y = interior.xy
                ax.fill(x, y, color="white")
                ax.plot(x, y, color="steelblue", linewidth=1)

        ax.scatter(
            [point.x for point in self.municipality.points],
            [point.y for point in self.municipality.points],
            color="blue",
            s=15,
            label=f"Distributed points ({len(self.municipality.points)})",
            zorder=3,
        )

        ax.scatter(
            self.municipality.center.x,
            self.municipality.center.y,
            color="red",
            marker="x",
            s=100,
            label="Center",
            zorder=4,
        )

        centroid = self.__get_distributed_points_centroid()
        ax.scatter(
            centroid.x,
            centroid.y,
            color="green",
            marker="x",
            s=100,
            label="Distributed points centroid",
            zorder=4,
        )

        ax.set_title(f"{self.municipality.name} ({self.municipality.code})")
        ax.set_xlabel("Longitude")
        ax.set_ylabel("Latitude")
        ax.set_aspect("equal")
        ax.legend()

        plt.show()

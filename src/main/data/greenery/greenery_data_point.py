from shapely import Point


class GreeneryDataPoint:

    def __init__(
            self,
            id: str,
            municipality_name: str,
            neighbourhood_name: str,
            center: Point,
            greenery_mean: float,
            greenery_std: float,
    ):
        self.id = id
        self.municipality_name = municipality_name
        self.neighbourhood_name = neighbourhood_name
        self.center = center
        self.greenery_mean = greenery_mean
        self.greenery_std = greenery_std

from shapely import Point


class GreeneryDataPoint:

    def __init__(
            self,
            id: str,
            center: Point,
            greenery_mean: float,
            greenery_std: float,
    ):
        self.id = id
        self.center = center
        self.greenery_mean = greenery_mean
        self.greenery_std = greenery_std

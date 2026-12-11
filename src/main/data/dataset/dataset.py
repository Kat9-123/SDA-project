import json
import logging
from pathlib import Path
import pickle
from collections.abc import Iterator
from src.main.data.dataset.datapoint import Datapoint
from src.main.data.municipalities.municipalities_loader import MunicipalitiesLoader
from src.main.data.greenery.greenery import Greenery
from src.main.data.weather import get_daily_temperature_data
from src.main import settings

logger = logging.getLogger(__name__)

DATASET_CACHE_PATH = Path("./cache/dataset")

COORDINATE_DECIMAL_PLACES = 5
YEAR_DAYS = 365

class Dataset():
    def __init__(self):
        self.datapoints: list[Datapoint] = []

        if Path.exists(DATASET_CACHE_PATH.with_suffix(".data")):
            self.__load_dataset()
            return
        self.__compose_dataset()

    def __load_dataset(self):
        print("Loading dataset from cache")
        path = DATASET_CACHE_PATH.with_suffix(".data")
        with path.open("rb") as file:
            self.datapoints = pickle.load(file)

    def __compose_dataset(self):
        logger.warning("Generating dataset")
        municipalities_loader = MunicipalitiesLoader(2022, Path("./data"))
        municipalities = municipalities_loader.load()

        greenery = Greenery(settings.DATASET_SELECTED_MUNICIPALITIES)
        self.datapoints = []

        for municipality in municipalities:
            print(f"Collecting data for {municipality.name}")
            temperature_sums = [0.] * YEAR_DAYS
            for temperature_sample_point in municipality.points:
                latitude = round(temperature_sample_point.y, COORDINATE_DECIMAL_PLACES)
                longitude = round(temperature_sample_point.x, COORDINATE_DECIMAL_PLACES)
                temperatures = get_daily_temperature_data(latitude,longitude)
                for i in range(len(temperatures)):
                    temperature_sums[i] += temperatures[i]
            daily_temperatures = [t / len(municipality.points) for t in temperature_sums]

            greenery_data_point = greenery.get_municipality(municipality.name)
            if greenery_data_point is None:
                continue

            mean_greenery = greenery_data_point.greenery_mean
            stddev_greenery = greenery_data_point.greenery_std
            # Center of buurt can be retrieved with greenery.center, returning a Shapely Point instance
            point = Datapoint(municipality, mean_greenery, stddev_greenery, daily_temperatures)
            self.datapoints.append(point)

        path = DATASET_CACHE_PATH.with_suffix(".data")
        with path.open("wb") as file:
            pickle.dump(self, file, protocol=pickle.HIGHEST_PROTOCOL)

    def __iter__(self) -> Iterator[Datapoint]:
        return iter(self.datapoints)
    def __getitem__(self, i) -> Datapoint:
        return self.datapoints[i]
    def __len__(self) -> int:
        return len(self.datapoints)
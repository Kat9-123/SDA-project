import json
import logging
from pathlib import Path
import numpy as np
import pickle
from collections.abc import Iterator
from src.main.data.dataset.datapoint import Datapoint
from src.main.data.municipalities.municipalities_loader import MunicipalitiesLoader
from src.main.data.greenery import Greenery
from src.main.data.weather import get_hourly_temperature_data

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
        print(f"Fetching temperature data for {sum(len(m.points) for m in municipalities)} points")

        greenery = Greenery()
        self.datapoints = []

        for municipality in municipalities:
            print(f"Collecting data for {municipality.name}")
            hourly_temperatures = np.zeros(YEAR_DAYS * 24)
            for temperature_sample_point in municipality.points:
                latitude = round(temperature_sample_point.y, COORDINATE_DECIMAL_PLACES)
                longitude = round(temperature_sample_point.x, COORDINATE_DECIMAL_PLACES)
                temperatures = get_hourly_temperature_data(latitude,longitude)
                hourly_temperatures += temperatures

            hourly_temperatures /= len(municipality.points)
            hourly_temperatures = np.asarray(hourly_temperatures).reshape(365, 24)

            if municipality.name not in greenery.data:
                # Some municipalities have the province they are in after their real name in their municipality.name
                print(f"{municipality.name} Adjusted name", " ".join(municipality.name.split()[:-1]))
                try:
                    greenery_entry = greenery.data[" ".join(municipality.name.split()[:-1])]
                except:
                    # ~3 municipalities are skipped right now
                    print("Failed to fetch greenery data. Skipping.")
                    continue
            else:
                greenery_entry = greenery.data[municipality.name]

            mean_greenery = greenery_entry["_mean"]
            stddev_greenery = greenery_entry["_stdev"]
            point = Datapoint(municipality, mean_greenery, stddev_greenery, hourly_temperatures)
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
import json
import logging
from pathlib import Path
import numpy as np
import pickle
from collections.abc import Iterator
from src.main.data.dataset.datapoint import Datapoint
from src.main.data.municipalities.municipalities_loader import MunicipalitiesLoader
from src.main.data.greenery.greenery import Greenery
from src.main.data.weather import get_hourly_temperature_data
from src.main.data.greenery.greenery import Greenery
from src.main import settings
from tqdm import tqdm
import random

logger = logging.getLogger(__name__)

DATASET_CACHE_PATH = Path("./data/dataset.data")

COORDINATE_DECIMAL_PLACES = 5
YEAR_DAYS = 365

GREENERY_SAMPLE_SIZE = 5000

class Dataset():
    def __init__(self):
        self.datapoints: list[Datapoint] = []

        if Path.exists(DATASET_CACHE_PATH):
            self.__load_dataset()
            return
        self.__compose_dataset()

    def __load_dataset(self):
        print("Loading dataset from cache")
        with DATASET_CACHE_PATH.open("rb") as file:
            self.datapoints = pickle.load(file)
        for point in self.datapoints:
            point.setup()
    def __compose_dataset(self):
        print("Composing dataset...")

        greenery = Greenery(set())
        print(f"Dataset contains {len(greenery.data_points)} neighbourhoods, of which {GREENERY_SAMPLE_SIZE} will be selected")

        self.datapoints = []

        random.seed(49389)
        selected_greenery_neighbourhoods = random.sample(greenery.data_points, GREENERY_SAMPLE_SIZE)
        print("Collecting temperature information...")
        for greenery_neighbourhood in tqdm(selected_greenery_neighbourhoods):
            #print(f"Collecting data for {greenery_neighbourhood.neighbourhood_name}, {greenery_neighbourhood.municipality_name}")

            latitude = round(greenery_neighbourhood.center.y, COORDINATE_DECIMAL_PLACES)
            longitude = round(greenery_neighbourhood.center.x, COORDINATE_DECIMAL_PLACES)
            hourly_temperatures = get_hourly_temperature_data(latitude,longitude)
            hourly_temperatures = np.asarray(hourly_temperatures).reshape(365, 24)

            mean_greenery = greenery_neighbourhood.greenery_mean
            stddev_greenery = greenery_neighbourhood.greenery_std
            # Center of buurt can be retrieved with greenery.center, returning a Shapely Point instance
            point = Datapoint(greenery_neighbourhood, mean_greenery, stddev_greenery, hourly_temperatures)
            self.datapoints.append(point)

        with DATASET_CACHE_PATH.open("wb") as file:
            pickle.dump(self, file, protocol=pickle.HIGHEST_PROTOCOL)
        for point in self.datapoints:
            point.setup()
        print("Dataset is ready and cached")
    def __iter__(self) -> Iterator[Datapoint]:
        return iter(self.datapoints)
    def __getitem__(self, i) -> Datapoint:
        return self.datapoints[i]
    def __len__(self) -> int:
        return len(self.datapoints)
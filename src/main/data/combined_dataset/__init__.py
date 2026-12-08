import json
from pathlib import Path
from statistics import mean
from src.main.data.municipalities.municipalities_loader import MunicipalitiesLoader
from src.main.data.municipalities.municipality import Municipality
import logging
import pickle

DAYS_PER_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
logger = logging.getLogger(__name__)

DATASET_CACHE_PATH = Path("./cache/dataset")

class Datapoint():
    def __init__(self, municipality: Municipality, greenery_pct: float, daily_temperatures: list[float]):
        self.municipality = municipality
        self.greenery_pct = greenery_pct
        self.average_temp = mean(daily_temperatures)

        self.daily_temperatures = daily_temperatures
        monthly_values = []
        start = 0

        for days in DAYS_PER_MONTH:
            monthly_values.append(daily_temperatures[start:start + days])
            start += days
        self.average_monthly_temps = list(map(mean, monthly_values))

class Dataset():
    def __init__(self):
        self.datapoints: Datapoint = []

        if Path.exists(DATASET_CACHE_PATH.with_suffix(".data")):
            self.__load_dataset()
            return
        self.__generate_dataset()

    def __load_dataset(self):
        path = DATASET_CACHE_PATH.with_suffix(".data")
        with path.open("rb") as file:
            self.datapoints = pickle.load(file)

    def toJSON(self):
        return json.dumps(
            self,
            default=lambda o: o.__dict__,
            sort_keys=True,
            indent=4)

    def __generate_dataset(self):
        logger.warning("Generating dataset")
        municipalities_loader = MunicipalitiesLoader(2026, Path("./data"))
        municipalities = municipalities_loader.load()

        self.datapoints = []
        for municipality in municipalities:
            point = Datapoint(municipality, 0.4, list(range(365)))
            self.datapoints.append(point)

        path = DATASET_CACHE_PATH.with_suffix(".data")
        with path.open("wb") as file:
            pickle.dump(self, file, protocol=pickle.HIGHEST_PROTOCOL)

    def __iter__(self):
        return iter(self.datapoints)


def test_point():
    dataset = Dataset()
    for i in dataset.datapoints:
        print(i.municipality.name)
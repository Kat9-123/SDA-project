import json
import logging
from pathlib import Path
import pickle
from collections.abc import Iterator
from src.main.data.dataset.datapoint import Datapoint
from src.main.data.municipalities.municipalities_loader import MunicipalitiesLoader


logger = logging.getLogger(__name__)

DATASET_CACHE_PATH = Path("./cache/dataset")


class Dataset():
    def __init__(self):
        self.datapoints: list[Datapoint] = []

        if Path.exists(DATASET_CACHE_PATH.with_suffix(".data")):
            self.__load_dataset()
            return
        self.__compose_dataset()

    def __load_dataset(self):
        path = DATASET_CACHE_PATH.with_suffix(".data")
        with path.open("rb") as file:
            self.datapoints = pickle.load(file)

    def __compose_dataset(self):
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

    def __iter__(self) -> Iterator[Datapoint]:
        return iter(self.datapoints)
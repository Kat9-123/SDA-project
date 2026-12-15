import json
from pathlib import Path
from typing import Any, Optional
from shapely import Point
from shapely.geometry import shape
import geopandas as gpd
from src.main.data.greenery.greenery_data_point import GreeneryDataPoint
from src.main.data import download_dataset
GREENERY_DATASET_URL = "https://data.rivm.nl/geo/ank/wfs?request=GetFeature&service=WFS&version=1.1.0&outputFormat=application%2Fjson&typeName=ank:rivm_2022_groenpercentage_kaart_per_buurt"
GREENERY_DATASET_PATH = Path("./data/rivm_2022_groenpercentage_kaart_per_buurt.json")
GREENERY_CACHE_PATH = Path("./cache/greenery.json")

class Greenery:
    """
    Download the dataset at https://www.nationaalgeoregister.nl/geonetwork/srv/dut/catalog.search#/metadata/fad5f00d-cdb8-45f4-a180-e813b3ae6c74
    Get the 2022, "buurten" level one in JSON
    Store it in the ./data folder
    """

    def __init__(
        self,
        municipalities: set[str],
    ):
        self.municipalities = municipalities
        self.data_points = []
        self.__setup()

    def __setup(self):
        """
        Checks if valid cache exists and loads it,
        if not parses dataset
        """
        if not self.__has_cache():
            self.__parse_dataset()
        else:
            if not self.__load_cache():
                self.__parse_dataset()

    def __has_cache(self):
        return GREENERY_CACHE_PATH.exists()

    def __load_cache(self) -> bool:
        """
        Loads cached data into self.data_points
        :return: True if cache is valid, false if not
        """
        with GREENERY_CACHE_PATH.open("r", encoding="utf-8") as file:
            cache = json.load(file)

        if set(cache["municipalities"]) != self.municipalities and not len(self.municipalities) == 0:
            return False

        self.data_points = [
            GreeneryDataPoint(
                id=point["id"],
                neighbourhood_name=point["neighbourhood_name"],
                municipality_name=point["municipality_name"],
                center=Point(*point["center"]),
                greenery_mean=point["greenery_mean"],
                greenery_std=point["greenery_std"],
            )
            for point in cache["data_points"]
        ]

        return True

    def __download_dataset(self):
        download_dataset(GREENERY_DATASET_URL, GREENERY_DATASET_PATH)
    def __parse_dataset(self):
        """
        Parses the dataset into self.data_points and creates a cache
        """

        if not GREENERY_DATASET_PATH.exists():
            print("Greenery dataset not found. Downloading...")
            self.__download_dataset()
            print("Downloaded greenery dataset")

        with GREENERY_DATASET_PATH.open("r", encoding="utf-8") as file:
            dataset = json.load(file)

        for feature in dataset["features"]:
            properties = feature["properties"]

            if properties["gm_naam"] not in self.municipalities and not len(self.municipalities) == 0:
                continue


            geometry = shape(feature["geometry"])
            centroid_4326 = gpd.GeoSeries(
                [geometry.centroid], crs="EPSG:28992"
            ).to_crs("EPSG:4326").iloc[0]
            print(type(centroid_4326))
            data_point = GreeneryDataPoint(
                id=properties["bu_code"],
                neighbourhood_name=properties["bu_naam"],
                municipality_name=properties["gm_naam"],
                center=centroid_4326, # type: ignore
                greenery_mean=properties["_mean"],
                greenery_std=properties["_stdev"],
            )


            self.data_points.append(data_point)

        self.__create_cache()

    def __create_cache(self):
        GREENERY_CACHE_PATH.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        cache = {
            "municipalities": sorted(self.municipalities),
            "data_points": [
                {
                    "id": point.id,
                    "neighbourhood_name": point.neighbourhood_name,
                    "municipality_name": point.municipality_name,
                    "center": [point.center.x, point.center.y],
                    "greenery_mean": point.greenery_mean,
                    "greenery_std": point.greenery_std,
                }
                for point in self.data_points
            ],
        }

        with GREENERY_CACHE_PATH.open("w", encoding="utf-8") as file:
            json.dump(cache, file, indent=4)

    def get_municipality(self, name: str) -> Optional[GreeneryDataPoint]:
        alternative_name = " ".join(name.split()[:-1])

        for point in self.data_points:
            if point.municipality_name == name or alternative_name == point.municipality_name:
                return point

        return None
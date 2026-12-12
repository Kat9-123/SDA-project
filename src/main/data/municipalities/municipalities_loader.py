from typing import List

import requests
from pathlib import Path
import geopandas as gpd
from src.main.data.municipalities.municipality import Municipality
from src.main.data import download_dataset
class MunicipalitiesLoader:

    def __init__(self, year: int, data_dir: Path):
        if year < 2016 or year > 2026:
            raise ValueError("Year must be between 2016 and 2026")

        self.year = year
        self.data_dir = data_dir

    def __get_dataset_url(self) -> str:
        return f"https://service.pdok.nl/cbs/gebiedsindelingen/atom/v1_0/downloads/cbsgebiedsindelingen{self.year}.gpkg"

    def __get_dataset_file_location(self) -> Path:
        return self.data_dir / f"municipalities{self.year}.gpkg"

    def __download_dataset(self):
        file_location = self.__get_dataset_file_location()

        if file_location.is_file():
            print(f"Municipalities dataset for {self.year} already downloaded")
            return

        print(f"Downloading municipalities dataset to {file_location}")
        download_dataset(self.__get_dataset_url(), file_location)
        print("\nMunicipalities downloaded")

    def load(self) -> List[Municipality]:
        self.__download_dataset()

        municipalities = gpd.read_file(
            self.__get_dataset_file_location(),
            layer="gemeente_gegeneraliseerd",
            columns=["statcode", "statnaam"]
        )

        # KNMI datasets use EPSG:4326, this dataset uses EPSG:28992
        centroids = municipalities.geometry.centroid
        centroids = centroids.to_crs("EPSG:4326")
        municipalities = municipalities.to_crs("EPSG:4326")

        result = []
        for index, row in municipalities.iterrows():
            code = row["statcode"]
            name = row["statnaam"]
            geometry = row.geometry
            centroid = centroids[index]
            result.append(Municipality(code, name, geometry, centroid))

        return result

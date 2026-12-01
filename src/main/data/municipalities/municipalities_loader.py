from typing import List

import requests
from pathlib import Path
import geopandas as gpd
from src.main.data.municipalities.municipality import Municipality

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

        self.data_dir.mkdir(parents=True, exist_ok=True)
        print(f"Downloading municipalities dataset to {file_location}")

        with requests.get(self.__get_dataset_url(), stream=True, timeout=60) as response:
            response.raise_for_status()
            total_size = int(response.headers.get("Content-Length", 0))

            downloaded_size = 0
            with open(file_location, "wb") as file:
                for chunk in response.iter_content(chunk_size=8192):
                    file.write(chunk)
                    downloaded_size += len(chunk)

                    if total_size > 0:
                        progress = downloaded_size / total_size * 100
                        downloaded_mb = downloaded_size / (2 ** 20)
                        total_mb = total_size / (2 ** 20)
                        print(f"\rProgress: {progress:.2f}% ({downloaded_mb:.1f}MB/{total_mb:.1f}MB)", end="", flush=True)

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

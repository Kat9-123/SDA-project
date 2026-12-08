import logging
from pathlib import Path

import rasterio

from src.main.data.municipalities.municipalities_loader import MunicipalitiesLoader
from src.main.data.weather import get_daily_temperature_data
from src.main.data.combined_dataset import test_point

logger = logging.getLogger(__name__)

GREENERY_DATASET_2022 = "data/rivm_20231221_groenkaart_10m_2022.tif"

def municipalities_test():
    municipalities_loader = MunicipalitiesLoader(2026, Path("./data"))
    municipalities = municipalities_loader.load()

    municipalities_with_center_outside_borders = 0
    for municipality in municipalities:
        if not municipality.polygons.contains(municipality.center):
            municipalities_with_center_outside_borders += 1

    print(f"Loaded {len(municipalities)} municipalities")
    print(f"The first one is named {municipalities[0].name}")
    print(f"There are {municipalities_with_center_outside_borders} municipalities with a center point outside the borders")

if __name__ == "__main__":
    logging.basicConfig(filename="logs.log",
                        format='%(asctime)s %(levelname)s: %(message)s',
                        filemode='a', level=logging.INFO)

    test_point()
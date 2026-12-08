from pathlib import Path

from src.main.data.municipalities.municipalities_loader import MunicipalitiesLoader
from src.main.data.municipalities.municipality import Municipality

class Datapoint():
    def __init__(self, municipality: Municipality, greenery_pct: float, average_temp: float):
        self.municipality = municipality
        self.greenery_pct = greenery_pct
        self.average_temp = average_temp

def get_dataset():
    municipalities_loader = MunicipalitiesLoader(2026, Path("./data"))
    municipalities = municipalities_loader.load()

    dataset = []
    
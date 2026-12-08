import json
from pathlib import Path
from statistics import mean
from src.main.data.municipalities.municipalities_loader import MunicipalitiesLoader
from src.main.data.municipalities.municipality import Municipality
import logging
import pickle

DAYS_PER_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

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

        # WINTER GOES FROM DECEMBER 2022 TO FEBRUARY 2022!!
        seasonal_values = [
            monthly_values[11] + monthly_values[0] + monthly_values[1], # Winter
            monthly_values[2] + monthly_values[3] + monthly_values[4],  # Spring
            monthly_values[5] + monthly_values[6] + monthly_values[7],  # Summer
            monthly_values[8] + monthly_values[9] + monthly_values[10], # Autumn
        ]
        self.average_seasonal_temps = list(map(mean, seasonal_values))

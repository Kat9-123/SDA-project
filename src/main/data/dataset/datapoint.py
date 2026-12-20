from src.main.data.greenery.greenery_data_point import GreeneryDataPoint
import numpy as np

DAYTIME_START_HOUR = 9
DAYTIME_END_HOUR = 19

DAYS_PER_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
MONTH_BOUNDS = np.cumsum([0] + DAYS_PER_MONTH)

def split_into_months(data):
    return [data[MONTH_BOUNDS[i]:MONTH_BOUNDS[i + 1]] for i in range(12)]

class Datapoint():
    def __init__(self, greenery_neighbourhood: GreeneryDataPoint, greenery_pct_mean: float, greenery_pct_stddev: float, hourly_temperatures: np.ndarray):
        self.greenery_neighbourhood = greenery_neighbourhood
        self.greenery_pct_mean = greenery_pct_mean
        self.greenery_pct_stddev = greenery_pct_stddev
        self.hourly_temperatures = hourly_temperatures

    def setup(self):
        """Split temperature information into maximums and daytime temperatures"""
        self.daytime_temperatures = self.hourly_temperatures[:, DAYTIME_START_HOUR:DAYTIME_END_HOUR + 1]
        self.average_daytime_temperatures = np.average(self.daytime_temperatures, axis=1)
        self.max_daily_temperatures = np.max(self.hourly_temperatures, axis=1)
        assert len(self.max_daily_temperatures) == 365
        assert len(self.average_daytime_temperatures) == 365
import requests_cache
import json
import logging
import time
import numpy as np
logger = logging.getLogger(__name__)

OPENMETEO_API_URL = "https://archive-api.open-meteo.com/v1/archive"
def __get_raw_weather_data(latitude: float, longitude: float) -> str:
    while True:
        cache_session = requests_cache.CachedSession("cache/weatherdata.cache", expire_after=-1)
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": "2022-01-01",
            "end_date": "2022-12-31",
            "hourly": ["temperature_2m"],
            "timezone": "Europe/Berlin",
        }
        response = cache_session.get(OPENMETEO_API_URL, params)
        if response.status_code != 200:
            if "Please try again in one minute" in response.text:
                print("\nRate limited. Waiting 60 seconds.")
                time.sleep(62)
                continue
            else:
                print(f"Failed to retrieve weather data: {response.text}")
                exit(1)
        if not response.from_cache:
            logger.info(f"Retrieved {response.url}")
        return response.text

def get_hourly_temperature_data(latitude: float, longitude: float) -> np.ndarray:
    raw_data = __get_raw_weather_data(latitude, longitude)
    data = json.loads(raw_data)
    temperatures = np.array(data["hourly"]["temperature_2m"])
    assert len(temperatures) % 24 == 0
    return temperatures

if __name__ == "__main__":
    # Amsterdam
    print(get_hourly_temperature_data(52.374, 4.8897))
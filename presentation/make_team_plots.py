from contextlib import redirect_stdout
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Save the figures without opening a window for each one.
import matplotlib.pyplot as plt
import numpy as np

from src.main.data.dataset.dataset import Dataset, DATASET_CACHE_PATH
from src.main.data.dataset.datapoint import split_into_months
from src.main.data.graphs import plot_basic_correlation, plot_temperature_vs_greenery
from src.main.data.graphs.temp_plots import plot_heatwave


def load_data():
    if not DATASET_CACHE_PATH.is_file() or DATASET_CACHE_PATH.stat().st_size < 1024:
        raise SystemExit("Run git lfs pull from the project folder first.")
    data = Dataset()
    if len(data) != 5000:
        raise ValueError("The slides use the sample of 5,000 neighbourhoods.")
    return data


def measurements(data):
    lat = np.array([i.greenery_neighbourhood.center.y for i in data])
    lon = np.array([i.greenery_neighbourhood.center.x for i in data])
    green = np.array([i.greenery_pct_mean for i in data])
    summer = []
    aug = []
    for i in data:
        months = split_into_months(i.average_daytime_temperatures)
        summer.append(np.average(np.concatenate(months[5:8])))
        aug.append(split_into_months(i.max_daily_temperatures)[7])

    aug = np.array(aug)
    days = np.arange(1, 32)
    wave = (days >= 9) & (days <= 16)
    temp = {}
    temp["annual_mean"] = np.array([np.average(i.daytime_temperatures) for i in data])
    temp["annual_max"] = np.array([np.max(i.max_daily_temperatures) for i in data])
    temp["summer"] = np.array(summer)
    temp["august_high"] = np.average(aug, axis=1)
    temp["rise"] = np.average(aug[:, wave], axis=1) - np.average(aug[:, ~wave], axis=1)
    return lat, lon, green, aug, temp


def save(name, xlabel, ylabel):
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout(pad=0.45)
    plt.savefig(Path("presentation/plots") / (name + ".png"), dpi=200)
    plt.close()


def make_plots(data):
    lat, lon, green, aug, temp = measurements(data)
    Path("presentation/plots").mkdir(exist_ok=True)
    plt.rcParams.update({"font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                         "font.size": 16, "axes.titlesize": 17, "lines.markersize": 2.5})

    plt.figure(figsize=(7.2, 4.6))
    plot_basic_correlation("Neighbourhood green cover", lon, green)
    save("longitude_green", "Longitude (°E)", "Green cover (%)")
    plt.figure(figsize=(7.2, 4.6))
    plot_basic_correlation("Mean daily high in August", lon, temp["august_high"])
    save("longitude_august", "Longitude (°E)", "Temperature (°C)")

    titles = {"annual_mean": "Annual daytime mean", "annual_max": "Annual maximum",
              "summer": "Summer daytime mean", "august_high": "Mean daily high in August",
              "rise": "Rise in daily highs during the heatwave"}
    for name in titles:
        if name in ("august_high", "rise"):
            plt.rcParams.update({"font.size": 14, "axes.titlesize": 15})
        plt.figure(figsize=(6.4, 4.8))
        # The original function prints the slope as r. check_results reports both separately.
        with redirect_stdout(None):
            plot_temperature_vs_greenery(titles[name], green, lat, lon, temp[name])
        ylabel = "Rise residual (°C)" if name == "rise" else "Temperature residual (°C)"
        save(name, "Green cover residual (percentage points)", ylabel)

    plot_heatwave(green, aug)
    save("heatwave_groups", "", "Heatwave minus other August days (°C)")


if __name__ == "__main__":
    make_plots(load_data())

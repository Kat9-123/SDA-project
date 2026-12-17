import matplotlib.pyplot as plt
from scipy.stats import linregress
from src.main.data.dataset.datapoint import split_into_months
from src.main.data.dataset.dataset import Dataset
import numpy as np
import statsmodels.api as sm

def plot_basic_correlation(plot_title: str, x: np.ndarray, y: np.ndarray):
    plt.title(plot_title)
    plt.scatter(x, y)
    lin = linregress(x,y)
    start = min(x)
    end = max(x)
    plt.plot([start, end],[lin.intercept + lin.slope * start, lin.intercept + lin.slope * end], c="r")
    print("p =", lin.pvalue, "r =", lin.rvalue)
    plt.show()


def plot_temperature_vs_greenery(plot_title,greenery, latitude, longitude, temperature):
    X = sm.add_constant(np.column_stack((greenery, latitude, longitude)))
    model = sm.OLS(temperature, X).fit()

    coordinates = sm.add_constant(np.column_stack((latitude, longitude)))

    greenery_adj = sm.OLS(greenery, coordinates).fit().resid
    temperature_adj = sm.OLS(temperature, coordinates).fit().resid

    plt.scatter(greenery_adj, temperature_adj)

    xline = np.linspace(greenery_adj.min(), greenery_adj.max(), 100)
    plt.plot(xline, model.params[1] * xline, color="red")

    plt.xlabel("Greenery adjusted for latitude and longitude")
    plt.ylabel("Temperature adjusted for latitude and longitude")
    plt.title(plot_title)
    print(f"p = {model.pvalues[1]:.4g} r = {model.params[1]:.4g}")
    plt.show()



def plot_all(dataset: Dataset):
    latitude = np.array([
        i.greenery_neighbourhood.center.y for i in dataset
    ])
    longitude = np.array([
        i.greenery_neighbourhood.center.x for i in dataset
    ])
    greenery = np.array([
        i.greenery_pct_mean for i in dataset
    ])
    temperature = np.array([
        np.average(i.daytime_temperatures)
        for i in dataset
    ])

    plot_basic_correlation("Latitude vs ---", latitude, temperature)
    plot_basic_correlation("Longitude vs ---", longitude, temperature)

    plot_basic_correlation("Latitude vs greenery", latitude, greenery)
    plot_basic_correlation("Longitude vs greenery", longitude, greenery)

    plot_temperature_vs_greenery("testtest",greenery, latitude, longitude, temperature)
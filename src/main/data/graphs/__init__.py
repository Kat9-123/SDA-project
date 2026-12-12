import matplotlib.pyplot as plt
from scipy.stats import linregress
from src.main.data.dataset.datapoint import split_into_months
from src.main.data.dataset.dataset import Dataset
import numpy as np


def basic_plot(dataset: Dataset):

    plt.title("Latitude vs Temperature")


    y = [i.greenery_neighbourhood.center.y for i in dataset]
    temp = [np.average(split_into_months(i.max_daily_temperatures)[7]) for i in dataset]
    plt.scatter(y, temp)
    lin = linregress(y,temp)
    plt.plot([min(y), max(y)],[lin.intercept + lin.slope * min(y), lin.intercept + lin.slope * max(y)], c="r")
    print("p =", lin.pvalue, "r =", lin.rvalue)
    plt.show()
    plt.title("Greenery percentage vs Temperature")
    temp = [temp - (lin.intercept + lin.slope * lat) for lat,temp in zip(y,temp)]
    y = [i.greenery_pct_mean for i in dataset]
    plt.scatter(y, temp)
    lin = linregress(y,temp)
    print("p =", lin.pvalue, "r =", lin.rvalue)
    plt.plot([min(y), max(y)],[lin.intercept + lin.slope * min(y), lin.intercept + lin.slope * max(y)], c="r")
    plt.show()
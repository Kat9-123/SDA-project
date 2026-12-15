import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import linregress
from src.main.data.dataset.datapoint import split_into_months
from src.main.data.dataset.dataset import Dataset, DATASET_CACHE_PATH


def plot_temp(lat, green, temp, title):
    # subtract the temperature predicted by latitude
    lin = linregress(lat, temp)
    diff = [t - (lin.intercept + lin.slope * y) for t, y in zip(temp, lat)]

    plt.figure()
    plt.title(title)
    plt.xlabel("Greenery (%)")
    plt.ylabel("Temperature residual (°C)")
    plt.scatter(green, diff)
    lin = linregress(green, diff)
    x = np.array([min(green), max(green)])
    plt.plot(x, lin.intercept + lin.slope * x, c="r")
    print(title, "p =", lin.pvalue, "r =", lin.rvalue)
    plt.show()


def plot_heatwave(green, aug):
    # KNMI national heatwave, 9 to 16 August 2022
    # https://www.knmi.nl/nederland-nu/klimatologie/lijsten/hittegolven
    days = np.arange(1, 32)
    wave = (days >= 9) & (days <= 16)
    hot = np.average(aug[:, wave], axis=1)
    other = np.average(aug[:, ~wave], axis=1)
    rise = hot - other

    q1, q3 = np.percentile(green, [25, 75])
    if q1 == q3:
        raise ValueError("The two greenery groups overlap")
    low = green <= q1
    high = green >= q3
    for name, group in [("least green", low), ("greenest", high)]:
        print(name, sum(group), "neighbourhoods")
        print("other days =", round(np.average(other[group]), 3),
              "heatwave =", round(np.average(hot[group]), 3),
              "rise =", round(np.average(rise[group]), 3))

    a = np.average(rise[low])
    b = np.average(rise[high])
    print("difference in rise, least green minus greenest =", round(a - b, 3), "°C")

    plt.figure()
    plt.title("Increase in daily highs, 9–16 August 2022")
    plt.ylabel("Heatwave minus other August days (°C)")
    labels = [f"Least green 25%\nMean = {a:.2f} °C", f"Greenest 25%\nMean = {b:.2f} °C"]
    plt.boxplot([rise[low], rise[high]], tick_labels=labels, showmeans=True)
    plt.show()


def temp_plots(dataset: Dataset):
    print("neighbourhoods =", len(dataset))
    lat = [i.greenery_neighbourhood.center.y for i in dataset]
    green = np.array([i.greenery_pct_mean for i in dataset])
    day = [np.average(i.average_daytime_temperatures) for i in dataset]
    high = [np.max(i.max_daily_temperatures) for i in dataset]

    summer = []
    aug = []
    for i in dataset:
        months = split_into_months(i.average_daytime_temperatures)
        summer.append(np.average(np.concatenate(months[5:8])))
        aug.append(split_into_months(i.max_daily_temperatures)[7])

    if not np.isfinite([lat, green, day, high, summer]).all():
        raise ValueError("Check for missing temperatures, latitude or greenery")

    plot_temp(lat, green, day, "Annual mean daytime temperature")
    plot_temp(lat, green, high, "Annual maximum temperature")
    plot_temp(lat, green, summer, "Mean daytime temperature in summer")
    plot_heatwave(green, np.array(aug))


if __name__ == "__main__":
    if not DATASET_CACHE_PATH.is_file() or DATASET_CACHE_PATH.stat().st_size < 1024:
        raise SystemExit("Dataset missing. Run git lfs pull from the project folder.")
    temp_plots(Dataset())

import numpy as np
import statsmodels.api as sm
from scipy.stats import linregress
from presentation.make_team_plots import load_data, measurements


def check_regression(lat, lon, green, temp):
    print("Green cover and longitude, r =", round(linregress(lon, green).rvalue, 3))
    print("August highs and longitude, r =", round(linregress(lon, temp["august_high"]).rvalue, 3))

    # Multiply the slope by 10 to compare, for example, 30% and 40% green cover.
    lat_only = sm.add_constant(np.column_stack((green, lat)))
    august = sm.OLS(temp["august_high"], lat_only).fit()
    print("August, latitude only, °C per 10 percentage points =", round(10 * august.params[1], 3))

    coordinates = sm.add_constant(np.column_stack((lat, lon)))
    x = sm.add_constant(np.column_stack((green, lat, lon)))
    green_adj = sm.OLS(green, coordinates).fit().resid
    print("With latitude and longitude, °C per 10 percentage points")
    for name in temp:
        model = sm.OLS(temp[name], x).fit()
        temp_adj = sm.OLS(temp[name], coordinates).fit().resid
        # Partial r is the correlation between the two sets of residuals.
        r = linregress(green_adj, temp_adj).rvalue
        print(name, "slope =", round(10 * model.params[1], 3), "partial r =", round(r, 3))
        if name in ("summer", "rise"):
            print("  Ordinary regression p =", f"{model.pvalues[1]:.6f}")
    print("These p-values assume independent errors. Many neighbourhoods share a record.")


def check_heatwave(green, aug, rise):
    q1, q3 = np.percentile(green, [25, 75])
    print("Green cover cutoffs (%) =", round(q1, 1), round(q3, 1))
    low = green <= q1
    high = green >= q3
    days = np.arange(1, 32)
    wave = (days >= 9) & (days <= 16)
    hot = np.average(aug[:, wave], axis=1)
    other = np.average(aug[:, ~wave], axis=1)
    for name, group in [("Least green", low), ("Greenest", high)]:
        print(name, sum(group), "neighbourhoods")
        print("Other days =", round(np.average(other[group]), 3),
              "heatwave =", round(np.average(hot[group]), 3),
              "rise =", round(np.average(rise[group]), 3))
    # Compare the groups before rounding the two means.
    print("Gap during the heatwave (°C) =", round(np.average(hot[low]) - np.average(hot[high]), 3))
    print("Difference in rises (°C) =", round(np.average(rise[low]) - np.average(rise[high]), 3))


def check_records(data):
    records = {}
    municipalities = set()
    apeldoorn = {}
    for i in data:
        site = i.greenery_neighbourhood
        municipalities.add(site.municipality_name)
        # Compare the complete year of hourly values, not just the annual mean.
        key = i.hourly_temperatures.tobytes()
        records[key] = records.get(key, 0) + 1
        if site.id in ("BU02000101", "BU02000807"):
            apeldoorn[site.id] = i.hourly_temperatures
            print(site.neighbourhood_name, round(i.greenery_pct_mean, 1), "% green cover")

    shared = sum(n for n in records.values() if n > 1)
    print("Municipalities =", len(municipalities), "distinct records =", len(records))
    print("Neighbourhoods sharing their record =", shared)
    same = apeldoorn["BU02000101"] == apeldoorn["BU02000807"]
    print("Matching hours in Binnenstad and Paleispark =", np.sum(same))


if __name__ == "__main__":
    data = load_data()
    lat, lon, green, aug, temp = measurements(data)
    print(len(data), "neighbourhoods, green cover (%) from", round(min(green), 2), "to", round(max(green), 2))
    check_regression(lat, lon, green, temp)
    check_heatwave(green, aug, temp["rise"])
    check_records(data)

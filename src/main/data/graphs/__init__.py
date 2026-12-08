import matplotlib.pyplot as plt

from src.main.data.dataset.dataset import Dataset



def basic_plot(dataset: Dataset):
    for i in dataset:
        plt.scatter(i.greenery_pct_mean, i.average_temp)
    plt.show()
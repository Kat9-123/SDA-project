from src.main.data.dataset.dataset import Dataset

def test_point():
    dataset = Dataset()
    for i in dataset.datapoints:
        print(i.average_seasonal_temps)
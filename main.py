import logging
from pathlib import Path


from src.main.data.dataset.dataset import DATASET_CACHE_PATH, Dataset
from src.main.data.graphs.temp_plots import temp_plots
from src.main.data.municipalities.municipality_visualizer import MunicipalityVisualizer
from src.main.data.municipalities.municipalities_loader import MunicipalitiesLoader

logger = logging.getLogger(__name__)



"""At first we tried to use municipalities for the project, but since that was too coarse. In a municipality
some places are far more greener than others, averaging out any cooling effect. This is why we switched to neighbourhoods."""
def municipalities_test():
    municipalities_loader = MunicipalitiesLoader(2026, Path("./data"))
    municipalities = municipalities_loader.load()
    municipality_to_visualize = None

    municipalities_with_center_outside_borders = 0
    for municipality in municipalities:
        if not municipality.polygons.contains(municipality.center):
            municipalities_with_center_outside_borders += 1
            if municipality_to_visualize is None:
                municipality_to_visualize = municipality

    print(f"Loaded {len(municipalities)} municipalities")
    print(f"The first one is named {municipalities[0].name}")
    print(f"There are {municipalities_with_center_outside_borders} municipalities with a center point outside the borders")

    amsterdam = list(filter(lambda x: x.name == "Amsterdam", municipalities))[0]
    baarle_nassau = list(filter(lambda x: x.name == "Baarle-Nassau", municipalities))[0]
    visualizer = MunicipalityVisualizer(amsterdam)
    visualizer.visualize()

if __name__ == "__main__":

    logging.basicConfig(filename="logs.log",
                        format='%(asctime)s %(levelname)s: %(message)s',
                        filemode='a', level=logging.INFO)

    temp_plots(Dataset())
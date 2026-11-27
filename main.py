import numpy as np
import scipy
import rasterio
import os

GREENERY_DATASET_2022 = "data/rivm_20231221_groenkaart_10m_2022.tif"

if __name__ == "__main__":
    with rasterio.open(GREENERY_DATASET_2022) as src:
        data = src.read(1)  # Read the first band
        print(data[10000][10301])
        print(data.shape)   # Dimensions (height, width)
        print(src.profile)  # Metadata
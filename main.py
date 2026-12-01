import numpy as np
import scipy
import rasterio
import os
import logging
logger = logging.getLogger(__name__)

GREENERY_DATASET_2022 = "data/rivm_20231221_groenkaart_10m_2022.tif"

if __name__ == "__main__":
    logging.basicConfig(filename="logs.log",
                        format='%(asctime)s %(levelname)s: %(message)s',
                        filemode='a', level=logging.INFO)

    with rasterio.open(GREENERY_DATASET_2022) as src:
        data = src.read(1)  # Read the first band
        print(data[10000][10301])
        print(data.shape)   # Dimensions (height, width)
        print(src.profile)  # Metadataa
# SDA-project

Project for the SDA course, looking at the relationship between greenery and temperature in Dutch neighbourhoods.

## Authors

- Erik van Tongeren
- Youri Scheepers
- Sam Fazel
- Tristan Laman

## Presentation

The final presentation can be found at [`docs/presentation.pptx`](docs/presentation.pptx).

## Data

- **Greenery:** the RIVM 2022 greenery percentage per neighbourhood (buurt), downloaded automatically from the RIVM WFS.
- **Temperature:** hourly 2022 temperatures from the [Open-Meteo](https://open-meteo.com/) archive API, requested per neighbourhood center.
- **Municipalities:** the municipality borders (`.gpkg` files in `data/`) are downloaded from the CBS area divisions (gebiedsindelingen) on [PDOK](https://service.pdok.nl/cbs/gebiedsindelingen/atom/v1_0/downloads/). These are only used by the municipality loader and visualizer, not by the main analysis.

From all neighbourhoods, a random sample of 5000 (fixed seed) is used. Everything is combined into one `Dataset`, which is cached in `data/dataset.data`.

## Project structure

```
.
├── main.py                 # Entry point
├── rivm.py                 # Helper classes for the raw RIVM GeoJSON
├── requirements.txt        # Python dependencies
├── docs/                   # Presentation source (pptx)
├── data/                   # Datasets (see below)
├── cache/                  # Cached API responses (created automatically)
├── logs.log                # Log file (created automatically)
└── src/main/
    ├── settings.py         # Settings for sampling and municipality selection
    └── data/
        ├── dataset/        # Dataset and Datapoint classes, combines greenery + temperature
        ├── greenery/       # Loading and parsing the RIVM greenery data
        ├── weather/        # Open-Meteo API calls (cached)
        ├── municipalities/ # Loading and visualizing municipality borders
        └── graphs/         # Plots and statistical analysis
```

Contents of `data/`:

- `dataset.data` is the cached, pre-built dataset (~350 MB), stored with **Git LFS**.
- `municipalities*.gpkg` are the municipality borders.
- `rivm_2022_groenpercentage_kaart_per_*.json` is the RIVM greenery data.

## How to run

### 1. Requirements

- Python 3 (we used a recent version, 3.9 is probably too old for the pinned package versions)
- [Git LFS](https://git-lfs.com/), needed to get the cached dataset

### 2. Get the code and the dataset

```bash
git lfs install
git clone <repository-url>
cd SDA-project
git lfs pull
```

If you cloned without Git LFS, `data/dataset.data` is only a tiny text pointer file and the program will crash when loading it. Run `git lfs pull` to fix that.

### 3. Install dependencies

Using a virtual environment is recommended:

```bash
python -m venv .venv
source .venv/bin/activate   # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run

Always run from the root of the repository, since the code uses relative paths like `./data`:

```bash
python main.py
```

This loads the dataset and shows the correlation plots (latitude/longitude vs. temperature and greenery) and the final partial regression of temperature against greenery. To get the per-season temperature plots, run `python -m src.main.data.graphs.temp_plots`.

Logs are written to `logs.log`.

## How the data is loaded

- If `data/dataset.data` exists, it is loaded and nothing is downloaded.
- If not, the program downloads the RIVM greenery dataset and makes API calls to Open-Meteo for every sampled neighbourhood. This takes a long time, and Open-Meteo rate limits requests (the program waits 60 seconds when that happens). Responses are cached in `cache/`, so a second run is much faster.
- To rebuild the dataset from scratch, delete `data/dataset.data`.

Some tweakable values (sampling, selected municipalities) are in [`src/main/settings.py`](src/main/settings.py).

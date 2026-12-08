import json

SRC = "./data/rivm_2022_groenpercentage_kaart_per_gemeente.json"
OUT_JSON = "./cache/gemeenten_groen.json"

def load_rivm(data: str) -> dict:
    """
    Load the RIVM GeoJSON from a file and return it as a dict.
    """
    with open(data, encoding="utf-8") as f:
        return json.load(f)

def convert_rivm_to_dict(raw: dict) -> dict:
    """
    Convert the RIVM GeoJSON to a dict keyed by municipality name.
    """
    features = {ft["properties"]["gm_naam"]: ft for ft in raw["features"]}

    # Safety check: duplicate names would silently overwrite entries
    assert len(features) == len(raw["features"]), "duplicate gm_naam found"

    raw["features"] = features
    return raw


class Greenery:
    def __init__(self):
        """
        Convert the RIVM GeoJSON to a dict keyed by municipality name, and write it to a JSON file.
        """

        # 1. Load the RIVM GeoJSON
        raw = load_rivm(SRC)

        # 2. Convert to dict keyed by municipality name
        raw = convert_rivm_to_dict(raw)
        features = raw["features"]

        self.data = {municipality : data["properties"] for municipality, data in features.items()}

        # 3. Write everything (features, geometry, CRS, metadata) to JSON
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False)

        print(f"{len(features)} municipalities written")




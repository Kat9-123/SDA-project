import json

class Municipality:
    def __init__(self, geometry: dict, code: str, name: str, stdev: float, mean: float, _min: float, _max: float):
        self.geometry = geometry
        self.code = code
        self.name = name
        self.stdev = stdev
        self.mean = mean
        self.min = _min
        self.max = _max

    def __getitem__(self, key: str):
        """
        Allow access to properties via dictionary-like syntax.
        """
        if key == "geometry":
            return self.geometry
        elif key == "code":
            return self.code
        elif key == "name":
            return self.name
        elif key == "stdev":
            return self.stdev
        elif key == "mean":
            return self.mean
        elif key == "min":
            return self.min
        elif key == "max":
            return self.max
        else:
            raise KeyError(f"Invalid key: {key}")

class Rivm:
    """
    Class to handle RIVM GeoJSON data.
    Use this class with the raw data loaded from the RIVM GeoJSON file.
    It provides methods to access municipalities by name and to convert the data back to a dictionary for JSON serialization.
    """

    def __init__(self, data: dict):
        self.total_features = data["totalFeatures"]
        self.number_matched = data["numberMatched"]
        self.number_returned = data["numberReturned"]
        self.timestamp = data["timeStamp"]
        self.crs = data["crs"]
        self.municipalities = {ft["properties"]["gm_naam"]: Municipality(
            geometry=ft["geometry"],
            code=ft["properties"]["gm_code"],
            name=ft["properties"]["gm_naam"],
            stdev=ft["properties"]["_stdev"],
            mean=ft["properties"]["_mean"],
            _min=ft["properties"]["_min"],
            _max=ft["properties"]["_max"]
        ) for ft in data["features"]}

    def __getitem__(self, name: str) -> Municipality:
        """
        Get a Municipality by name.
        """
        return self.municipalities[name]

    def to_dict(self) -> dict:
        """
        Convert the Rivm object back to a dict suitable for JSON serialization.
        """
        return {
            "totalFeatures": self.total_features,
            "numberMatched": self.number_matched,
            "numberReturned": self.number_returned,
            "timestamp": self.timestamp,
            "crs": self.crs,
            "features": [
                {
                    "type": "Feature",
                    "geometry": m.geometry,
                    "properties": {
                        "gm_code": m.code,
                        "gm_naam": m.name,
                        "stdev": m.stdev,
                        "mean": m.mean,
                        "min": m.min,
                        "max": m.max
                    }
                } for m in self.municipalities.values()
            ]
        }

    def save_to_json(self, filename: str) -> None:
        """
        Save the Rivm object to a JSON file.
        """
        with open(filename, "w", encoding="utf-8") as f:
            return json.dump(self.to_dict(), f, ensure_ascii=False, indent=4)
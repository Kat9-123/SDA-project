from pathlib import Path

import requests


DATA_FOLDER = Path("./data")
def download_dataset(url, file_path):
    Path(DATA_FOLDER).mkdir(parents=True, exist_ok=True)

    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        total_size = int(response.headers.get("Content-Length", 0))

        downloaded_size = 0
        with open(file_path, "wb") as file:
            for chunk in response.iter_content(chunk_size=8192):
                file.write(chunk)
                downloaded_size += len(chunk)

                if total_size > 0:
                    progress = downloaded_size / total_size * 100
                    downloaded_mb = downloaded_size / (2 ** 20)
                    total_mb = total_size / (2 ** 20)
                    print(f"\rProgress: {progress:.2f}% ({downloaded_mb:.1f}MB/{total_mb:.1f}MB)", end="", flush=True)
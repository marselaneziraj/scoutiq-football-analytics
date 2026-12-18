"""Download public match JSON, retaining a validated, resumable local cache."""

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "data/raw"
LOGO = ROOT / "assets/statsbomb.png"


def fetch(key):
    path = CACHE / key
    if path.exists():
        return json.loads(path.read_bytes())
    path.parent.mkdir(parents=True, exist_ok=True)
    for attempt, org in enumerate(["hudl", "statsbomb", "hudl"]):
        url = f"https://raw.githubusercontent.com/{org}/open-data/master/data/{key}"
        try:
            with urlopen(url, timeout=40) as response:
                raw = response.read()
            data = json.loads(raw)
            if not isinstance(data, list) or not data:
                raise ValueError("Empty or unexpected response")
            tmp = path.with_suffix(".part")
            tmp.write_bytes(raw)
            tmp.replace(path)
            return data
        except (OSError, ValueError) as exc:
            if attempt == 2:
                raise RuntimeError(
                    f"Failed to load {key}. Retry or populate data/raw from hudl/open-data."
                ) from exc
            time.sleep(1 + attempt)


def download(competition=55, season=282, limit=None):
    matches = sorted(
        fetch(f"matches/{competition}/{season}.json"),
        key=lambda m: (m["match_date"], m["match_id"]),
    )[:limit]

    def cache_match(m):
        fetch(f"events/{m['match_id']}.json")
        print(m["match_id"], flush=True)

    with ThreadPoolExecutor(5) as pool:
        list(pool.map(cache_match, matches))
    return matches


if __name__ == "__main__":
    download()

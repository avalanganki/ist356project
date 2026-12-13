"""Download the MTA static subway schedule (GTFS zip) into the cache."""

from pathlib import Path

import requests

import config

TIMEOUT_SECONDS = 60


def download_static_schedule(url: str = config.STATIC_GTFS_URL, dest: Path | None = None) -> Path:
    """Download the GTFS zip unless a cached copy exists. Returns the local path."""
    dest = dest or config.CACHE_DIR / "gtfs_subway.zip"
    if dest.exists():
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    response = requests.get(url, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    tmp = dest.with_name(dest.name + ".tmp")
    tmp.write_bytes(response.content)
    tmp.replace(dest) 
    return dest

if __name__ == "__main__":
    print(f"Saved to {download_static_schedule()}")
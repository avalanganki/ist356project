"""Download the MTA static subway schedule (GTFS zip) into the cache."""
import logging
import time
from pathlib import Path

import requests

import config

TIMEOUT_SECONDS = 60
log = logging.getLogger("acquire")


def download_static_schedule(url: str = config.STATIC_GTFS_URL, dest: Path | None = None,
                             max_age_hours: float = config.STATIC_MAX_AGE_HOURS) -> Path:
    """Download the GTFS zip unless a cached copy newer than max_age_hours exists."""
    dest = dest or config.STATIC_GTFS_PATH
    if dest.exists() and time.time() - dest.stat().st_mtime < max_age_hours * 3600:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        response = requests.get(url, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
    except requests.RequestException:
        if dest.exists():
            log.warning("Download failed; using cached schedule from %s", time.ctime(dest.stat().st_mtime))
            return dest
        raise
    tmp = dest.with_name(dest.name + ".tmp")
    tmp.write_bytes(response.content)
    tmp.replace(dest)
    return dest


if __name__ == "__main__":
    print(f"Saved to {download_static_schedule()}")
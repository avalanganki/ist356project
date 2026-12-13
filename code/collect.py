"""Poll the MTA subway real-time feeds and save each response as a raw snapshot.

Run from the repo root:
    python code/collect.py              # uses COLLECTION_MINUTES from config
    python code/collect.py --minutes 5  # short test run
"""
import argparse
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

import config

log = logging.getLogger("collect")


def fetch_feed(url: str, timeout: int = config.REQUEST_TIMEOUT_SECONDS) -> bytes:
    """Download one feed and return the raw protobuf bytes. Raises on HTTP errors."""
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    if not response.content:
        raise ValueError(f"Empty response from {url}")
    return response.content


def save_snapshot(content: bytes, feed_name: str, fetched_at: datetime, raw_dir: Path = config.RAW_DIR) -> Path:
    """Write bytes to raw_dir/<feed>/<UTC timestamp>.pb. Writes to a temp file first."""
    folder = raw_dir / feed_name
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / f"{fetched_at.strftime('%Y%m%dT%H%M%SZ')}.pb"
    tmp = dest.with_name(dest.name + ".tmp")
    tmp.write_bytes(content)
    tmp.replace(dest)
    return dest


def collect_once(feeds: dict[str, str] = config.SUBWAY_FEEDS, raw_dir: Path = config.RAW_DIR) -> list[Path]:
    """Fetch every feed once. A failing feed is logged and skipped so the others still save."""
    fetched_at = datetime.now(timezone.utc)
    saved = []
    for name, url in feeds.items():
        try:
            saved.append(save_snapshot(fetch_feed(url), name, fetched_at, raw_dir))
        except (requests.RequestException, ValueError) as err:
            log.warning("Skipped %s: %s", name, err)
    return saved


def collect(minutes: float, interval: int = config.POLL_INTERVAL_SECONDS) -> int:
    """Poll all feeds every `interval` seconds for `minutes`. Returns the number of files saved."""
    end = time.monotonic() + minutes * 60
    total = 0
    while time.monotonic() < end:
        started = time.monotonic()
        saved = collect_once()
        total += len(saved)
        log.info("Saved %d/%d feeds (total %d)", len(saved), len(config.SUBWAY_FEEDS), total)
        time.sleep(max(0, interval - (time.monotonic() - started)))
    return total


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minutes", type=float, default=config.COLLECTION_MINUTES)
    args = parser.parse_args()
    try:
        count = collect(args.minutes)
        print(f"Done. Saved {count} snapshots to {config.RAW_DIR}")
    except KeyboardInterrupt:
        print("Stopped early. Snapshots saved so far are kept.")

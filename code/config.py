"""Project settings. Anything private or environment-specific is read from .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

# code/config.py lives one level below the repo root
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

# Folders
CACHE_DIR = ROOT / "cache"            # static schedule zip and raw snapshots (git-ignored)
RAW_DIR = CACHE_DIR / "raw"           # one subfolder per feed of .pb snapshots
OUTPUT_DIR = ROOT / "output"          # processed tables the dashboard reads

# Static schedule (GTFS)
STATIC_GTFS_URL = "https://rrgtfsfeeds.s3.amazonaws.com/gtfs_subway.zip"

# Real-time feeds (GTFS-Realtime). The MTA no longer requires an API key for these.
FEED_BASE_URL = os.getenv(
    "MTA_FEED_BASE_URL",
    "https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/nyct%2Fgtfs",
)
FEED_SUFFIXES = {
    "1234567S": "",
    "ACE": "-ace",
    "BDFM": "-bdfm",
    "G": "-g",
    "JZ": "-jz",
    "L": "-l",
    "NQRW": "-nqrw",
    "SIR": "-si",
}
SUBWAY_FEEDS = {name: FEED_BASE_URL + suffix for name, suffix in FEED_SUFFIXES.items()}

# Collection
REQUEST_TIMEOUT_SECONDS = 20
POLL_INTERVAL_SECONDS = 30            # feeds refresh about every 30 seconds
COLLECTION_MINUTES = int(os.getenv("COLLECTION_MINUTES", "60"))

# Analysis
MIN_TRIPS_PER_LINE = 30               # ignore lines with too few observations to rank

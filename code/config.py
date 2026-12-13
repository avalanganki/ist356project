"""Project settings. Secrets are read from the environment."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

# TODO: confirm the current subway real-time feed URL and whether a key is required
# on the MTA developer page before filling these in.
REALTIME_FEED_URL = os.getenv("MTA_REALTIME_URL", "")
MTA_API_KEY = os.getenv("MTA_API_KEY", "")

POLL_INTERVAL_SECONDS = 30          # feed refreshes about every 30 seconds
COLLECTION_DAYS = 14                # two-week collection window
MIN_TRIPS_PER_LINE = 30             # ignore lines with too few observations to rank
CACHE_DIR = ROOT / "cache"                # static schedule and raw snapshots (git-ignored)
STATIC_GTFS_URL = "https://rrgtfsfeeds.s3.amazonaws.com/gtfs_subway.zip"
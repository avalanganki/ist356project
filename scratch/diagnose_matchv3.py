"""v3: does the supplemented schedule (planned weekend work) explain the missing trips?"""
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import acquire
import config
import transform
from parse import parse_all, read_static_table

SUPP_URL = "https://rrgtfsfeeds.s3.amazonaws.com/gtfs_supplemented.zip"   # guess: confirm it downloads
zp = acquire.download_static_schedule(SUPP_URL, config.CACHE_DIR / "gtfs_supplemented.zip")
print("Files:", zipfile.ZipFile(zp).namelist())

arr = transform.last_predictions(parse_all())
arr["trip_key"] = transform.trip_key(arr["trip_id"])
date = arr["start_date"].iloc[0]
trips = read_static_table(zp, "trips")
trips["trip_key"] = transform.trip_key(trips["trip_id"])

try:
    base = transform.active_services(read_static_table(zp, "calendar"), date)
except KeyError:
    base = set()
try:
    cd = read_static_table(zp, "calendar_dates")
    today = cd[cd["date"] == date]
    added = set(today.loc[today["exception_type"] == "1", "service_id"])
    removed = set(today.loc[today["exception_type"] == "2", "service_id"])
except KeyError:
    added, removed = set(), set()

active_ids = (base | added) - removed
print(f"Active service_ids: {len(active_ids)} (base {len(base)}, added {len(added)}, removed {len(removed)})")
active = trips[trips["service_id"].isin(active_ids)]
arr["key_today"] = arr["trip_key"].isin(set(active["trip_key"]))
print(arr.groupby("feed")["key_today"].mean().round(2))
print("Duplicate keys:", active.duplicated("trip_key").sum())
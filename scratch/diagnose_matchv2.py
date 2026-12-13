"""v2: after trip_key, why do the 1/2/3/6, C and L trains still not match?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import config
import transform
from parse import parse_all, read_static_table

zp = config.CACHE_DIR / "gtfs_subway.zip"
arr = transform.last_predictions(parse_all())
arr["trip_key"] = transform.trip_key(arr["trip_id"])
trips = read_static_table(zp, "trips")
cal = read_static_table(zp, "calendar")
trips["trip_key"] = transform.trip_key(trips["trip_id"])
active = trips[trips["service_id"].isin(transform.active_services(cal, arr["start_date"].iloc[0]))]

print("Real-time keys the regex could not read:", arr["trip_key"].isna().sum())
arr["key_any_day"] = arr["trip_key"].isin(set(trips["trip_key"]))
arr["key_today"] = arr["trip_key"].isin(set(active["trip_key"]))
print(arr.groupby("feed")[["key_any_day", "key_today"]].mean().round(2), "\n")

print("Active service_ids:", sorted(active["service_id"].unique()))
miss = arr[(arr["feed"] == "1234567S") & ~arr["key_today"]]
print("\nUnmatched 1234567S keys:", miss["trip_key"].drop_duplicates().head(8).tolist())
print("Static route 1 keys today:", active.loc[active["route_id"] == "1", "trip_key"].head(8).tolist())
print("Duplicate schedule keys:", active.duplicated("trip_key").sum())
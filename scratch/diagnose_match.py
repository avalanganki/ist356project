"""Why do 58% of arrivals fail to match the schedule?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import config
import transform
from parse import parse_all, read_static_table

zp = config.CACHE_DIR / "gtfs_subway.zip"
arr = transform.last_predictions(parse_all())
trips = read_static_table(zp, "trips")
sched = transform.scheduled_arrivals(
    read_static_table(zp, "stop_times"), trips,
    read_static_table(zp, "calendar"), arr["start_date"].unique(),
)

arr["id_found"] = arr["trip_id"].isin(set(sched["rt_trip_id"]))
print(arr.groupby("feed")["id_found"].agg(["mean", "size"]), "\n")

joined = arr.merge(sched, left_on=["trip_id", "start_date", "stop_id"],
                   right_on=["rt_trip_id", "start_date", "stop_id"])
print(f"Joined before 60-min filter: {len(joined)}\n")

print("Unmatched real-time IDs:", arr.loc[~arr["id_found"], "trip_id"].drop_duplicates().head(8).tolist())
print("Static IDs:", trips["trip_id"].sample(8, random_state=1).tolist())
"""Join real-time arrivals to the schedule and compute delay per line."""
import pandas as pd

import config
from delay import is_late

TZ = "America/New_York"
ARRIVAL_WINDOW_SECONDS = 90     # guess: about three polling intervals
MAX_ABS_DELAY_MINUTES = 60      # guess: bigger gaps are probably mismatched trips
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def last_predictions(rt: pd.DataFrame) -> pd.DataFrame:
    """Final prediction per trip and stop, kept only when the train plausibly arrived."""
    rt = rt.sort_values("snapshot_ts")
    last = rt.groupby(["trip_id", "start_date", "stop_id"], as_index=False).last()
    final_ts = rt.groupby("feed")["snapshot_ts"].max().rename("final_ts")
    last = last.merge(final_ts, on="feed")
    dropped_out = last["snapshot_ts"] < last["final_ts"]          # not still pending at end
    near_arrival = last["arrival_ts"] <= last["snapshot_ts"] + ARRIVAL_WINDOW_SECONDS
    return last[dropped_out & near_arrival].drop(columns="final_ts")


def active_services(calendar: pd.DataFrame, service_date: str) -> set[str]:
    """service_ids running on a YYYYMMDD date."""
    day = DAYS[pd.to_datetime(service_date, format="%Y%m%d").day_of_week]
    on = (
        (calendar[day] == "1")
        & (calendar["start_date"] <= service_date)
        & (calendar["end_date"] >= service_date)
    )
    return set(calendar.loc[on, "service_id"])


def scheduled_arrivals(stop_times, trips, calendar, service_dates) -> pd.DataFrame:
    """Scheduled arrival datetimes for every trip running on the given dates."""
    active = pd.concat(
        [trips.loc[trips["service_id"].isin(active_services(calendar, d)), ["trip_id"]].assign(start_date=d)
         for d in service_dates],
        ignore_index=True,
    )
    sched = stop_times.merge(active, on="trip_id")[["trip_id", "start_date", "stop_id", "arrival_time"]]
    # GUESS: real-time trip_id is the end of the static one, e.g. "..._000600_1..N03R"
    sched["rt_trip_id"] = sched["trip_id"].str.extract(r"(\d{6}_[^_]+)$")[0]
    base = pd.to_datetime(sched["start_date"], format="%Y%m%d")
    sched["scheduled"] = (base + pd.to_timedelta(sched["arrival_time"])).dt.tz_localize(
        TZ, ambiguous="NaT", nonexistent="NaT"
    )                   
    sched["trip_key"] = trip_key(sched["trip_id"])                                           # handles "25:01:00"
    return sched.drop(columns="trip_id")


def add_delays(arrivals: pd.DataFrame, sched: pd.DataFrame) -> pd.DataFrame:
    """Inner join on trip key, date, stop; delay_minutes = actual - scheduled."""
    df = arrivals.assign(trip_key=trip_key(arrivals["trip_id"])).merge(
        sched, on=["trip_key", "start_date", "stop_id"]
    )
    actual = pd.to_datetime(df["arrival_ts"], unit="s", utc=True).dt.tz_convert(TZ)
    df["delay_minutes"] = (actual - df["scheduled"]).dt.total_seconds() / 60
    return df[df["delay_minutes"].abs() <= MAX_ABS_DELAY_MINUTES]


def summarize_by_line(df: pd.DataFrame, min_trips: int = config.MIN_TRIPS_PER_LINE) -> pd.DataFrame:
    """One row per route: trips, arrivals, median delay, late rate."""
    out = (
        df.assign(late=df["delay_minutes"].apply(is_late))
        .groupby("route_id")
        .agg(
            trips=("trip_id", "nunique"),
            arrivals=("stop_id", "size"),
            median_delay=("delay_minutes", "median"),
            late_rate=("late", "mean"),
        )
        .reset_index()
    )
    return out[out["trips"] >= min_trips].sort_values("late_rate", ascending=False)

def trip_key(trip_ids: pd.Series) -> pd.Series:
    """Origin time + route + direction, e.g. '083200_2..N'. Drops the path suffix,
    which often differs between the static schedule and the real-time feed."""
    return trip_ids.str.extract(r"(\d{6}_\w+?\.{1,2}[NS])")[0]

if __name__ == "__main__":
    from parse import parse_all, read_static_table

    zp = config.CACHE_DIR / "gtfs_subway.zip"
    arrivals = last_predictions(parse_all())
    sched = scheduled_arrivals(
        read_static_table(zp, "stop_times"),
        read_static_table(zp, "trips"),
        read_static_table(zp, "calendar"),
        arrivals["start_date"].unique(),
    )
    delays = add_delays(arrivals, sched)
    print(f"Matched {len(delays):,} of {len(arrivals):,} arrivals ({len(delays) / max(len(arrivals), 1):.0%})")
    print(summarize_by_line(delays, min_trips=1))
"""Read the static schedule and raw real-time snapshots into DataFrames."""
import logging
import zipfile
from pathlib import Path

import pandas as pd
from google.protobuf.message import DecodeError
from google.transit import gtfs_realtime_pb2

import config

log = logging.getLogger("parse")

RT_COLUMNS = ["feed", "snapshot_ts", "trip_id", "route_id", "start_date", "stop_id", "arrival_ts"]


def read_static_table(zip_path: Path, name: str) -> pd.DataFrame:
    """Read one .txt table (e.g. 'stop_times') from the GTFS zip. All columns as strings."""
    with zipfile.ZipFile(zip_path) as z:
        with z.open(f"{name}.txt") as f:
            return pd.read_csv(f, dtype=str)


def parse_snapshot(path: Path) -> pd.DataFrame:
    """One .pb file -> one row per predicted stop arrival."""
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(path.read_bytes())
    rows = []
    for entity in feed.entity:
        if not entity.HasField("trip_update"):
            continue
        trip = entity.trip_update.trip
        for stu in entity.trip_update.stop_time_update:
            if stu.HasField("arrival") and stu.arrival.time:
                rows.append({
                    "feed": path.parent.name,
                    "snapshot_ts": feed.header.timestamp,
                    "trip_id": trip.trip_id,
                    "route_id": trip.route_id,
                    "start_date": trip.start_date,
                    "stop_id": stu.stop_id,
                    "arrival_ts": stu.arrival.time,
                })
    return pd.DataFrame(rows, columns=RT_COLUMNS)


def parse_all(raw_dir: Path = config.RAW_DIR, feeds: dict[str, str] = config.SUBWAY_FEEDS) -> pd.DataFrame:
    """Parse snapshots for the configured feeds only. Corrupt or partial files are logged and skipped."""
    frames = []
    for name in feeds:
        for path in sorted((raw_dir / name).glob("*.pb")):
            try:
                frames.append(parse_snapshot(path))
            except DecodeError as err:
                log.warning("Skipped %s: %s", path.name, err)
    if not frames:
        return pd.DataFrame(columns=RT_COLUMNS)
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    rt = parse_all()
    if rt.empty:
        raise SystemExit(f"No snapshots in {config.RAW_DIR}. Run collect.py first.")
    print(f"{len(rt):,} real-time rows from {rt['snapshot_ts'].nunique()} snapshots")
    print(rt.sample(min(5, len(rt)), random_state=1))

    stop_times = read_static_table(config.CACHE_DIR / "gtfs_subway.zip", "stop_times")
    print(stop_times["trip_id"].sample(5, random_state=1).tolist())
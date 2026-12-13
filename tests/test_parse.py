import zipfile

import pandas as pd
from google.transit import gtfs_realtime_pb2

import parse


def make_pb(path, trip_id="000600_1..N03R", stop_id="101N", arrival=1765650000):
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.header.gtfs_realtime_version = "1.0"
    feed.header.timestamp = 1765649970
    ent = feed.entity.add(id="1")
    ent.trip_update.trip.trip_id = trip_id
    ent.trip_update.trip.route_id = "1"
    ent.trip_update.trip.start_date = "20261213"
    stu = ent.trip_update.stop_time_update.add(stop_id=stop_id)
    stu.arrival.time = arrival
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(feed.SerializeToString())


def test_parse_snapshot_one_row(tmp_path):
    p = tmp_path / "1234567S" / "a.pb"
    make_pb(p)
    df = parse.parse_snapshot(p)
    assert len(df) == 1
    assert df.loc[0, "stop_id"] == "101N"
    assert df.loc[0, "feed"] == "1234567S"


def test_parse_all_skips_corrupt_file(tmp_path):
    make_pb(tmp_path / "ACE" / "good.pb")
    (tmp_path / "ACE" / "bad.pb").write_bytes(b"not protobuf")
    assert len(parse.parse_all(tmp_path)) == 1


def test_parse_all_empty_folder(tmp_path):
    df = parse.parse_all(tmp_path)
    assert df.empty and list(df.columns) == parse.RT_COLUMNS


def test_read_static_table(tmp_path):
    zp = tmp_path / "g.zip"
    with zipfile.ZipFile(zp, "w") as z:
        z.writestr("stop_times.txt", "trip_id,stop_id,arrival_time\nT1,101N,25:01:00\n")
    df = parse.read_static_table(zp, "stop_times")
    assert df.loc[0, "arrival_time"] == "25:01:00"

def test_parse_all_ignores_unlisted_feeds(tmp_path):
    make_pb(tmp_path / "ACE" / "a.pb")
    make_pb(tmp_path / "SIR" / "a.pb")
    df = parse.parse_all(tmp_path, feeds={"ACE": ""})
    assert df["feed"].unique().tolist() == ["ACE"]
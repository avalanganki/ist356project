import pandas as pd

import transform

TZ = transform.TZ


def test_last_predictions_keeps_arrived_drops_skipped_and_pending():
    rt = pd.DataFrame({
        "feed": ["A"] * 5,
        "snapshot_ts": [100, 130, 100, 130, 160],
        "trip_id": ["t1", "t1", "t2", "t2", "t3"],
        "route_id": ["A"] * 5,
        "start_date": ["20261213"] * 5,
        "stop_id": ["s1"] * 5,
        "arrival_ts": [150, 140, 900, 900, 200],
    })
    out = transform.last_predictions(rt)
    assert out["trip_id"].tolist() == ["t1"]      # t2 skipped, t3 still pending
    assert out["arrival_ts"].iloc[0] == 140       # last prediction wins


def test_scheduled_arrivals_after_midnight():
    stop_times = pd.DataFrame({"trip_id": ["SUN-00_000600_1..N03R"], "stop_id": ["101N"], "arrival_time": ["25:00:00"]})
    trips = pd.DataFrame({"trip_id": ["SUN-00_000600_1..N03R"], "service_id": ["SUN"], "route_id": ["1"]})
    cal = pd.DataFrame([{**{d: "0" for d in transform.DAYS}, "sunday": "1",
                         "service_id": "SUN", "start_date": "20261001", "end_date": "20270101"}])
    s = transform.scheduled_arrivals(stop_times, trips, cal, ["20261213"])
    assert s.loc[0, "rt_trip_id"] == "000600_1..N03R"
    assert s.loc[0, "scheduled"] == pd.Timestamp("2026-12-14 01:00", tz=TZ)


def test_add_delays_minutes():
    sched = pd.DataFrame({
        "rt_trip_id": ["x"], "start_date": ["20261213"], "stop_id": ["101N"],
        "arrival_time": ["12:00:00"], "scheduled": [pd.Timestamp("2026-12-13 12:00", tz=TZ)],
    })
    arrivals = pd.DataFrame({
        "trip_id": ["x"], "start_date": ["20261213"], "stop_id": ["101N"], "route_id": ["1"],
        "arrival_ts": [int(pd.Timestamp("2026-12-13 12:06", tz=TZ).timestamp())],
    })
    assert transform.add_delays(arrivals, sched)["delay_minutes"].iloc[0] == 6


def test_summarize_filters_small_lines():
    df = pd.DataFrame({"route_id": ["A", "A", "B"], "trip_id": ["1", "2", "3"],
                       "stop_id": ["s"] * 3, "delay_minutes": [6, 0, 10]})
    out = transform.summarize_by_line(df, min_trips=2)
    assert out["route_id"].tolist() == ["A"]
    assert out["late_rate"].iloc[0] == 0.5

    assert s.loc[0, "trip_key"] == "000600_1..N"        # in test_scheduled_arrivals_after_midnight

sched = pd.DataFrame({                               # in test_add_delays_minutes
    "trip_key": ["000600_1..N"], "start_date": ["20261213"], "stop_id": ["101N"],
    "arrival_time": ["12:00:00"], "scheduled": [pd.Timestamp("2026-12-13 12:00", tz=TZ)],
})
arrivals = pd.DataFrame({
    "trip_id": ["000600_1..N01R"], "start_date": ["20261213"], "stop_id": ["101N"], "route_id": ["1"],
    "arrival_ts": [int(pd.Timestamp("2026-12-13 12:06", tz=TZ).timestamp())],
})

def test_trip_key_ignores_path_suffix():
    ids = pd.Series(["083200_2..N01R", "084950_D..S", "085550_A..N86X003", "X-Sunday-00_112150_GS.N04R"])
    assert transform.trip_key(ids).tolist() == ["083200_2..N", "084950_D..S", "085550_A..N", "112150_GS.N"]
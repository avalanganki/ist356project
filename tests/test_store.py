import pandas as pd

import store


def test_round_trip_keeps_columns_and_text_ids(tmp_path):
    delays = pd.DataFrame({
        "route_id": ["7"], "trip_id": ["t"], "start_date": ["20261213"], "stop_id": ["701N"],
        "scheduled": [pd.Timestamp("2026-12-13 12:00", tz="America/New_York")],
        "arrival_ts": [1765645560], "delay_minutes": [6.0], "trip_key": ["drop me"],
    })
    summary = pd.DataFrame({"route_id": ["7"], "trips": [1], "arrivals": [1],
                            "median_delay": [6.0], "late_rate": [1.0]})
    store.save_outputs(delays, summary, tmp_path)
    d, s = store.load_outputs(tmp_path)
    assert list(d.columns) == store.DELAY_COLUMNS
    assert d.loc[0, "route_id"] == "7" and s.loc[0, "route_id"] == "7"
    assert not list(tmp_path.glob("*.tmp"))


def test_load_outputs_missing_folder_raises(tmp_path):
    import pytest
    with pytest.raises(FileNotFoundError):
        store.load_outputs(tmp_path / "nope")
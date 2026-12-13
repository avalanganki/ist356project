"""Write pipeline output to CSV and read it back for the dashboard."""
from pathlib import Path

import pandas as pd

import config

DELAYS_FILE = "arrival_delays.csv"
SUMMARY_FILE = "line_summary.csv"
DELAY_COLUMNS = ["route_id", "trip_id", "start_date", "stop_id", "scheduled", "arrival_ts", "delay_minutes"]
TEXT_COLUMNS = {"route_id": str, "trip_id": str, "start_date": str, "stop_id": str}


def write_csv(df: pd.DataFrame, name: str, out_dir: Path = config.OUTPUT_DIR) -> Path:
    """Write via a temp file so a crash never leaves a half-written CSV."""
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / name
    tmp = dest.with_name(dest.name + ".tmp")
    df.to_csv(tmp, index=False)
    tmp.replace(dest)
    return dest


def save_outputs(delays: pd.DataFrame, summary: pd.DataFrame, out_dir: Path = config.OUTPUT_DIR) -> list[Path]:
    return [
        write_csv(delays[DELAY_COLUMNS], DELAYS_FILE, out_dir),
        write_csv(summary, SUMMARY_FILE, out_dir),
    ]


def load_outputs(out_dir: Path = config.OUTPUT_DIR) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read both CSVs. route_id stays text so '7' is not read as the number 7."""
    delays = pd.read_csv(out_dir / DELAYS_FILE, dtype=TEXT_COLUMNS, parse_dates=["scheduled"])
    summary = pd.read_csv(out_dir / SUMMARY_FILE, dtype={"route_id": str})
    return delays, summary
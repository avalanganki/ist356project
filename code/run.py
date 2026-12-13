"""Run the full pipeline: schedule -> snapshots -> delays -> CSVs in output/.

    python code/run.py                # use snapshots already in cache/raw
    python code/run.py --collect 60   # collect for 60 minutes first
"""
import argparse
import logging
import sys
from pathlib import Path

import requests

import acquire
import collect
import config
import parse
import store
import transform

log = logging.getLogger("run")


def run_pipeline(collect_minutes: float = 0) -> list[Path]:
    zip_path = acquire.download_static_schedule()
    if collect_minutes:
        collect.collect(collect_minutes)

    rt = parse.parse_all()
    if rt.empty:
        raise RuntimeError(f"No snapshots in {config.RAW_DIR}. Try: python code/run.py --collect 5")

    arrivals = transform.last_predictions(rt)
    if arrivals.empty:
        raise RuntimeError("No completed arrivals yet. Collect for longer.")

    sched = transform.scheduled_arrivals(
        parse.read_static_table(zip_path, "stop_times"),
        parse.read_static_table(zip_path, "trips"),
        parse.read_static_table(zip_path, "calendar"),
        arrivals["start_date"].unique(),
        parse.read_static_table(zip_path, "calendar_dates"),
    )

    delays = transform.add_delays(arrivals, sched)
    summary = transform.summarize_by_line(delays)
    log.info("Matched %d of %d arrivals (%.0f%%)", len(delays), len(arrivals), 100 * len(delays) / len(arrivals))
    log.info("%d lines have at least %d trips", len(summary), config.MIN_TRIPS_PER_LINE)
    return store.save_outputs(delays, summary)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--collect", type=float, default=0, metavar="MINUTES")
    args = parser.parse_args()
    try:
        paths = run_pipeline(args.collect)
    except (RuntimeError, FileNotFoundError, requests.RequestException) as err:
        log.error(err)
        sys.exit(1)
    print("Saved:", *paths, sep="\n  ")
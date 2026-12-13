# NYC Subway Delays by Line

This project builds an end-to-end data pipeline that measures how often New York City subway trains run behind schedule. It compares the MTA's published static schedule (GTFS) against real-time arrival data (GTFS-Realtime) and calculates a late rate for each line, where a train counts as late when it arrives five or more minutes after its scheduled time. The results feed a dashboard that ranks lines by reliability, which is useful for riders choosing routes and for anyone studying service quality across the system.

## Data Sources
- **MTA static subway schedule (GTFS):** https://rrgtfsfeeds.s3.amazonaws.com/gtfs_subway.zip
- **MTA subway real-time feeds (GTFS-Realtime):** [URL TBD], polled every 30 seconds

## Installation
1. Clone the repository:
   git clone https://github.com/avalanganki/ist356project.git
2. Open in the dev container, or install dependencies:
   pip install -r requirements.txt
3. Create a `.env` file in the repository root:
   MTA_REALTIME_URL=<feed url>
   MTA_API_KEY=<only if required>

## Running the Pipeline
python code/run.py          # acquire, parse, transform, store
streamlit run code/app.py   # launch the dashboard

## Running Tests
pytest tests

## Project Structure
- `code/acquire.py` downloads and caches the static schedule
- `code/collect.py` polls the real-time feed
- `code/parse.py` decodes protobuf snapshots into tables
- `code/transform.py` joins scheduled and actual arrivals, computes delay
- `code/delay.py` defines lateness and late rate
- `code/store.py` writes processed output
- `code/app.py` dashboard
- `tests/` unit and smoke tests

## AI Use Statement
I used Claude chat for this project. 
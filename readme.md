# NYC Subway Delays by Line

This project builds an end-to-end Python data pipeline that measures how often New York City subway lines run late. It compares the MTA's published schedule (GTFS) with its real-time train feeds (GTFS-Realtime), treats each train's final predicted arrival at a stop as its actual arrival, and calculates the delay against the scheduled time. A train counts as late when it arrives five or more minutes behind schedule. The results feed a Streamlit dashboard that ranks lines by late rate and lets the viewer change the late threshold to see how the rankings shift.

## Data Sources

| Source | Format | Use |
| --- | --- | --- |
| [MTA supplemented subway schedule](https://rrgtfsfeeds.s3.amazonaws.com/gtfs_supplemented.zip) | GTFS zip | Scheduled arrival times, including planned service changes such as weekend work |
| MTA subway real-time feeds (`https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/nyct%2Fgtfs` plus 7 line-group suffixes) | GTFS-Realtime protobuf | Predicted arrival times for trains in service, polled every 30 seconds |

Both sources are public and do not require an API key. More information is available on the [MTA developer page](https://www.mta.info/developers).

## Installation

**Option 1: Dev container (recommended).** Open the repository in VS Code and choose "Reopen in Container." The course image includes pandas, requests, Streamlit, and pytest, and the container installs the remaining packages from `requirements.txt`.

**Option 2: Local Python 3.10 or later.**

```bash
git clone https://github.com/avalanganki/ist356project.git
cd ist356project
pip install -r requirements.txt pandas requests streamlit altair
```

No `.env` file is required. Optional settings:

```
COLLECTION_MINUTES=60
MTA_FEED_BASE_URL=https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/nyct%2Fgtfs
```

## Running the Project

**View the dashboard right away** (uses the committed output in `output/`):

```bash
streamlit run code/app.py
```

**Collect new data and rebuild the output:**

```bash
python code/run.py --collect 60     # collect for 60 minutes, then process
```

Or collect and process separately:

```bash
python code/collect.py              # polls the feeds for COLLECTION_MINUTES
python code/run.py                  # processes everything in cache/raw
```

**Run the tests:**

```bash
pytest tests
```

## How It Works

1. `acquire.py` downloads the supplemented schedule and re-downloads it when the cached copy is more than 12 hours old.
2. `collect.py` polls the real-time feeds and saves each response as a raw snapshot in `cache/raw/`.
3. `parse.py` decodes the snapshots and the schedule tables into DataFrames.
4. `transform.py` keeps each stop's final prediction and drops stops a train likely skipped. It builds scheduled times for the services running that day, joins the two sources on origin time, route, and direction, and summarizes delays by line.
5. `store.py` writes `arrival_delays.csv` and `line_summary.csv` to `output/`.
6. `app.py` reads `output/` and displays the dashboard.

`run.py` runs steps 1 and 3 through 5 in one command, and step 2 as well when you pass `--collect`.

## Project Structure

```
code/       pipeline modules and the dashboard
tests/      unit and smoke tests
scratch/    diagnosis scripts from development
output/     processed CSVs the dashboard reads
cache/      schedule zip and raw snapshots (not committed)
```

## Limitations

- Real-time data only provides predictions, so the last prediction stands in for the actual arrival and cannot be verified.
- About 10% of arrivals do not match the schedule, and these may not be spread evenly across lines.
- The data covers about one hour on a Sunday afternoon and does not include weekday or rush-hour service.
- The Staten Island Railway is excluded because its trips did not match the supplemented schedule.

## Development History

The commit history and the `scratch/` folder show how the pipeline developed. The match rate between real-time and scheduled trips started at 42%. Joining on origin time, route, and direction (instead of the full trip ID) raised it to 54%. Switching to the supplemented schedule, which includes planned weekend service changes, raised it to 90%.

## AI Use Statement

I used Claude (Anthropic) by chat throughout this project, as well as VScode implemented Copilot. It had access to my code folder, but for actual code I had it put snippets in chat for me to review. I used it to review the requirements against my progress, providing a checklist along the way. I outlined my initial work, the data to be used, and the structure. I sketched a dashboard mockup with metric cards for filtering, a line chart, a histogram of delays, and a detail table. Claude built a prototype close to my sketch, which I approved because the additions and different visualizations made more sense. I also considered a box plot of delays by line but left it out to keep the dashboard simple. I used Claude then to draft code that I then reviewed, understood, ran, and tested in my own environment. I also used it to prototype the dashboard from my ideas. With my permission, I had Claude edit a few files directly that were causing me errors early in the project. After that, I used the Copilot fix remaining syntax issues. 

AI output was not always correct, which is why I did not allow it to edit my files for the most part. I let it at the beginning, but then thought about the consequence of it being wrong so I would either ask in chat or edit with Copilot. Claude's first approach of matching real-time trips to the schedule assumed the full trip IDs would line up, and so did I. My diagnostic script (v1) showed this failed for most trains. I made the design decisions myself, including how to define arrivals, given that there is no ground truth. All code in this repository are items I own and can explain myself. 
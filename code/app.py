"""Streamlit dashboard: NYC subway delays by line.

    streamlit run code/app.py
"""
import altair as alt
import pandas as pd
import streamlit as st

import config
import store

TZ = "America/New_York"
ON_TIME, LATE = "#1D9E75", "#D85A30"
HIGHLIGHT_RATE = 0.25            # bars at or above this late rate turn orange

st.set_page_config(page_title="NYC subway delays", layout="centered")


@st.cache_data
def load_delays() -> pd.DataFrame:
    delays, _ = store.load_outputs()
    delays["scheduled"] = pd.to_datetime(delays["scheduled"], utc=True).dt.tz_convert(TZ)
    return delays


def line_stats(delays: pd.DataFrame, threshold: int, min_trips: int) -> pd.DataFrame:
    """Late rate per line at the chosen threshold."""
    out = (
        delays.assign(late=delays["delay_minutes"] >= threshold)
        .groupby("route_id")
        .agg(trips=("trip_id", "nunique"),
             median_delay=("delay_minutes", "median"),
             late_rate=("late", "mean"))
        .reset_index()
    )
    return out[out["trips"] >= min_trips].sort_values("late_rate", ascending=False)


try:
    delays = load_delays()
except FileNotFoundError:
    st.error("No pipeline output found. Run: python code/run.py")
    st.stop()

# Header
st.title("NYC subway delays by line")
start, end = delays["scheduled"].min(), delays["scheduled"].max()
st.caption(f"Data: {start:%a %b %d, %I:%M %p} to {end:%I:%M %p}")

# Controls
c1, c2 = st.columns(2)
picked = c1.multiselect("Lines", sorted(delays["route_id"].unique()), placeholder="All lines")
threshold = c2.slider("Late threshold (minutes)", 1, 10, 5)
min_trips = st.sidebar.number_input("Minimum trips per line", 1, 200, config.MIN_TRIPS_PER_LINE)

view = delays[delays["route_id"].isin(picked)] if picked else delays
stats = line_stats(view, threshold, min_trips)

# Metrics
m1, m2 = st.columns(2)
m1.metric("Arrivals analyzed", f"{len(view):,}")
m2.metric("Late rate, all lines", f"{(view['delay_minutes'] >= threshold).mean():.0%}")

if stats.empty:
    st.warning(f"No lines have at least {min_trips} trips. Lower the minimum in the sidebar.")
    st.stop()

# Late rate by line
st.subheader("Late rate by line")
bars = alt.Chart(stats).mark_bar().encode(
    x=alt.X("late_rate:Q", title="Late rate", axis=alt.Axis(format="%")),
    y=alt.Y("route_id:N", sort="-x", title=None),
    color=alt.condition(alt.datum.late_rate >= HIGHLIGHT_RATE, alt.value(LATE), alt.value(ON_TIME)),
    tooltip=["route_id", "trips",
             alt.Tooltip("median_delay:Q", format=".1f"),
             alt.Tooltip("late_rate:Q", format=".0%")],
)
st.altair_chart(bars, use_container_width=True)

# Delay distribution
st.subheader("Delay distribution (minutes)")
hist = view.assign(
    minute=view["delay_minutes"].clip(-5, 15).round().astype(int),
    status=(view["delay_minutes"] >= threshold).map({True: "Late", False: "On time"}),
)
dist = alt.Chart(hist).mark_bar().encode(
    x=alt.X("minute:O", title="Minutes vs schedule (clipped at -5 and 15)"),
    y=alt.Y("count():Q", title="Arrivals"),
    color=alt.Color("status:N",
                    scale=alt.Scale(domain=["On time", "Late"], range=[ON_TIME, LATE]),
                    legend=alt.Legend(title=None, orient="top")),
)
st.altair_chart(dist, use_container_width=True)

# Detail table
st.subheader("Detail")
st.dataframe(
    stats.assign(late_rate=stats["late_rate"] * 100).rename(columns={
        "route_id": "Line", "trips": "Trips",
        "median_delay": "Median delay", "late_rate": "Late rate",
    }),
    hide_index=True,
    column_config={
        "Median delay": st.column_config.NumberColumn(format="%.1f min"),
        "Late rate": st.column_config.NumberColumn(format="%.0f%%"),
    },
)
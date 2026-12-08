"""
CS 230 Final Project - Uber NYC Pickups Explorer
Ariel Arias
Section 6
Dataset:  Uber NYC pickups, April 2014 (sample of 3,000 pickups)
App URL:  http://localhost:8501/

Description:
    An interactive explorer for a rideshare driver who wants to decide
    WHEN to work and WHERE to wait for fares in New York City.
    The app answers three connected questions:
        1. Which hours of the day are busiest?
        2. Which days of the week are busiest during the hours I plan to work?
        3. Where are pickups concentrated at those times?

LLM used:   Claude (Anthropic)
References: Streamlit docs (docs.streamlit.io), PyDeck docs (deckgl.readthedocs.io),
            Altair docs (altair-viz.github.io), pandas docs (pandas.pydata.org)
"""

from pathlib import Path

import altair as alt
import pandas as pd
import pydeck as pdk
import streamlit as st

# ----------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------

# Relative path so the app runs on any computer (and on Streamlit Cloud).
DATA_PATH = Path(__file__).parent / "data" / "uber_nyc_pickups_april2014_sample.csv"

WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday",
                 "Friday", "Saturday", "Sunday"]
WEEKEND_DAYS = ["Saturday", "Sunday"]

# Colors used on the map (one per dispatch base) and in the charts.
BASE_COLORS = {
    "B02512": [230, 25, 75],
    "B02598": [60, 180, 75],
    "B02617": [0, 130, 200],
    "B02682": [245, 130, 48],
    "B02764": [145, 30, 180],
}
DEFAULT_POINT_COLOR = [128, 128, 128]
HIGHLIGHT_COLOR = "#E4572E"   # busiest hour / weekday bars
NORMAL_COLOR = "#4C78A8"      # all other bars

# Time-of-day blocks used in the pivot table.
TIME_BLOCK_BINS = [-1, 5, 11, 16, 20, 23]
TIME_BLOCK_LABELS = ["Overnight (12-5 am)", "Morning (6-11 am)",
                     "Afternoon (12-4 pm)", "Evening (5-8 pm)",
                     "Late night (9-11 pm)"]


# ----------------------------------------------------------------------
# Data loading and preparation
# ----------------------------------------------------------------------

@st.cache_data
def load_data():
    """Read the CSV, clean it, and add the columns the app needs."""
#Original AI code:
    
    # df = pd.read_csv(DATA_PATH)

    # Convert the text timestamp (e.g. "4/1/2014 0:06:00") to a real datetime.
    # df["Date/Time"] = pd.to_datetime(df["Date/Time"], format="%m/%d/%Y %H:%M:%S")

    # Drop any rows with missing values and tidy the base codes.
    # df = df.dropna(subset=["Date/Time", "Lat", "Lon", "Base"])
    # df["Base"] = df["Base"].str.strip().str.upper()

    # New columns derived from the timestamp.
    # df["Date"] = df["Date/Time"].dt.date
    # df["Hour"] = df["Date/Time"].dt.hour
    # df["Weekday"] = df["Date/Time"].dt.day_name()
    # df["DayType"] = df["Weekday"].isin(WEEKEND_DAYS).map({True: "Weekend",
    #                                                      False: "Weekday"})
    # df["TimeBlock"] = pd.cut(df["Hour"], bins=TIME_BLOCK_BINS,
    #                         labels=TIME_BLOCK_LABELS)
    # return df

    #[INPUT_CHECK] AUGMENT
    # The original code assumed the CSV existed and had all required columns.
    # The revised code uses try/except to handle file errors and if statements
    # to check for missing columns before processing the data.
    # It also handles invalid timestamps and checks if the dataset is empty.
    # Example: if the CSV is missing Lat, the app displays
    # "Missing required column: Lat" and stops instead of crashing.

    try:
        df = pd.read_csv(DATA_PATH)
    except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
        st.error(f"Unable to read the Uber data: {error}")
        st.stop()

    required_columns = ["Date/Time", "Lat", "Lon", "Base"]

    for column in required_columns:
        if column not in df.columns:
            st.error(f"Missing required column: {column}")
            st.stop()

    # Convert the text timestamp to a real datetime.
    df["Date/Time"] = pd.to_datetime(
        df["Date/Time"], format="%m/%d/%Y %H:%M:%S", errors="coerce")

    # Drop any rows with missing values and tidy the base codes.
    df = df.dropna(subset=["Date/Time", "Lat", "Lon", "Base"])
    df["Base"] = df["Base"].str.strip().str.upper()

    # New columns derived from the timestamp.
    df["Date"] = df["Date/Time"].dt.date
    df["Hour"] = df["Date/Time"].dt.hour
    df["Weekday"] = df["Date/Time"].dt.day_name()
    df["DayType"] = df["Weekday"].isin(WEEKEND_DAYS).map({
        True: "Weekend", False: "Weekday"})
    df["TimeBlock"] = pd.cut(df["Hour"], bins=TIME_BLOCK_BINS,
                             labels=TIME_BLOCK_LABELS)

    if df.empty:
        st.error("No valid pickup records remain.")
        st.stop()

    return df

def hour_label(hour):
    """Turn 0-23 into a friendly label such as '7 am' or '5 pm'."""

    # Original AI code:
    
    # suffix = "am" if hour < 12 else "pm"
    # return f"{hour % 12 or 12} {suffix}"

    #[AI_REWRITE] REVISE / REWRITE
    # The original code used a conditional expression and modulo.
    # The revised code uses simple if, elif, and else statements
    # to make the conversion easier to read and understand.
    # Example: an input of 17 subtracts 12 and returns "5 pm".

    # Handle midnight.
    if hour == 0:
        return "12 am"

    # Handle morning hours.
    elif hour < 12:
        return f"{hour} am"

    # Handle noon.
    elif hour == 12:
        return "12 pm"

    # Convert afternoon and evening hours.
    else:
        return f"{hour - 12} pm"


def filter_data(df, weekdays=None, hour_range=None):
    """Return only the rows that match the chosen conditions."""

    # Original AI-generated code:
    
    # result = df
    # if weekdays is not None:
    #    result = result[result["Weekday"].isin(weekdays)]
    # if hour_range is not None:
    #    start, end = hour_range
    #    result = result[(result["Hour"] >= start) & (result["Hour"] <= end)]
    # return result

    #[REUSE_FUNC] IDENTIFY & EXPLAIN
    # This function filters pickup data by selected days and hours.
    # Both parameters default to None, meaning no filter is applied
    # unless specific days or hours are provided.
    # The function is reused in all three question tabs to avoid
    # repeating the same filtering code.
    # Example: given pickups on Monday at hour 17, Monday at hour 10,
    # and Tuesday at hour 18, weekdays=["Monday"] and hour_range=(17, 21)
    # returns only the Monday pickup at 17.

    result = df

    if weekdays is not None:
        result = result[result["Weekday"].isin(weekdays)]

    if hour_range is not None:
        start, end = hour_range
        result = result[(result["Hour"] >= start) & (result["Hour"] <= end)]

    return result

def show_empty_warning(message):
    """Display a friendly message when a filter leaves no data."""
    st.warning(message)


# ----------------------------------------------------------------------
# Charts
# ----------------------------------------------------------------------

def make_hour_chart(subset, show_percent):
    """Bar chart of pickups for each hour of the day (Question 1)."""
    counts = (subset.groupby("Hour").size()
              .reindex(range(24), fill_value=0)
              .rename("Pickups")
              .reset_index())
    counts["Percent"] = counts["Pickups"] / counts["Pickups"].sum() * 100

    # Mark the busiest hour so it gets its own color and legend entry.
    peak_hour = counts.loc[counts["Pickups"].idxmax(), "Hour"]
    counts["Group"] = counts["Hour"].apply(
        lambda h: "Busiest hour" if h == peak_hour else "Other hours")

    y_column = "Percent" if show_percent else "Pickups"
    y_title = "Share of pickups (%)" if show_percent else "Number of pickups"

    chart = (
        alt.Chart(counts)
        .mark_bar()
        .encode(
            x=alt.X("Hour:O", title="Hour of day (0 = midnight, 23 = 11 pm)",
                    axis=alt.Axis(labelAngle=0)),
            y=alt.Y(f"{y_column}:Q", title=y_title),
            color=alt.Color("Group:N", title="Legend",
                            scale=alt.Scale(domain=["Busiest hour", "Other hours"],
                                            range=[HIGHLIGHT_COLOR, NORMAL_COLOR])),
            tooltip=[alt.Tooltip("Hour:O", title="Hour"),
                     alt.Tooltip("Pickups:Q", title="Pickups"),
                     alt.Tooltip("Percent:Q", title="Share (%)", format=".1f")],
        )
        .properties(title="Pickups by hour of day", height=350)
    )
    return chart, int(peak_hour)


def make_weekday_chart(avg_per_day):
    """Bar chart of average pickups per day for each weekday (Question 2)."""
    chart_data = avg_per_day.rename("AvgPickups").reset_index()
    chart_data.columns = ["Weekday", "AvgPickups"]
    chart_data["DayType"] = chart_data["Weekday"].isin(WEEKEND_DAYS).map(
        {True: "Weekend", False: "Weekday"})

    chart = (
        alt.Chart(chart_data)
        .mark_bar()
        .encode(
            x=alt.X("Weekday:N", sort=WEEKDAY_ORDER, title="Day of the week",
                    axis=alt.Axis(labelAngle=0)),
            y=alt.Y("AvgPickups:Q", title="Average pickups per day (sample)"),
            color=alt.Color("DayType:N", title="Type of day",
                            scale=alt.Scale(domain=["Weekday", "Weekend"],
                                            range=[NORMAL_COLOR, HIGHLIGHT_COLOR])),
            tooltip=[alt.Tooltip("Weekday:N", title="Day"),
                     alt.Tooltip("AvgPickups:Q", title="Avg pickups per day",
                                 format=".1f")],
        )
        .properties(title="Average pickups per day during your chosen hours",
                    height=350)
    )
    return chart


# ----------------------------------------------------------------------
# Map
# ----------------------------------------------------------------------

def make_map(subset, layer_choice):
    """Build a PyDeck map of pickups, either a heatmap or colored points."""
    map_data = subset[["Lat", "Lon", "Base"]].copy()
    map_data["Time"] = subset["Date/Time"].dt.strftime("%a %b %d, %I:%M %p")
    map_data["Color"] = map_data["Base"].apply(
        lambda base: BASE_COLORS.get(base, DEFAULT_POINT_COLOR))

    if layer_choice == "Heatmap (density)":
        layer = pdk.Layer(
            "HeatmapLayer",
            data=map_data,
            get_position="[Lon, Lat]",
            radius_pixels=45,
            intensity=1.5,
            threshold=0.05,
        )
        tooltip = None   # heatmaps do not support hover tooltips
    else:
        layer = pdk.Layer(
            "ScatterplotLayer",
            data=map_data,
            get_position="[Lon, Lat]",
            get_fill_color="Color",
            get_radius=90,
            opacity=0.75,
            pickable=True,
        )
        tooltip = {"html": "<b>Base:</b> {Base}<br/><b>Time:</b> {Time}"}

    view = pdk.ViewState(latitude=40.73, longitude=-73.97, zoom=10, pitch=0)
    return pdk.Deck(layers=[layer], initial_view_state=view,
                    tooltip=tooltip, map_style="light")


def top_grid_squares(subset, how_many=5):
    """Find the busiest small areas by rounding coordinates to 2 decimals.

    Rounding to 0.01 degrees groups pickups into squares of roughly
    1.1 km (north-south) by 0.8 km (east-west).
    """
    grid = subset.copy()
    grid["Lat (approx.)"] = grid["Lat"].round(2)
    grid["Lon (approx.)"] = grid["Lon"].round(2)
    top = (grid.groupby(["Lat (approx.)", "Lon (approx.)"])
           .size()
           .reset_index(name="Pickups")
           .sort_values("Pickups", ascending=False)
           .head(how_many)
           .reset_index(drop=True))
    top.index = top.index + 1   # rank starts at 1
    top.index.name = "Rank"
    return top


# ----------------------------------------------------------------------
# Page sections (one per question)
# ----------------------------------------------------------------------

def question_1(df):
    """Question 1: Which hours of the day are busiest?"""
    st.subheader("Question 1: Which hours of the day are busiest?")
    st.write("Choose the days you could work. The chart shows how pickups are "
             "spread across the 24 hours of those days.")

    days = st.multiselect("Days of the week", WEEKDAY_ORDER,
                          default=WEEKDAY_ORDER, key="q1_days")
    metric = st.radio("Show the chart as", ["Number of pickups", "Share of pickups (%)"],
                      horizontal=True, key="q1_metric")

    if not days:
        st.info("Select at least one day to see the chart.")
        return

    subset = filter_data(df, weekdays=days)
    if subset.empty:
        show_empty_warning("No pickups match those bases and days. "
                           "Try adding more bases in the sidebar.")
        return

    chart, peak_hour = make_hour_chart(subset, metric == "Share of pickups (%)")
    st.altair_chart(chart, width="stretch")

    # Original AI-generated code:
    
    # col1, col2 = st.columns(2)
    # col1.metric("Pickups in selection", f"{len(subset):,}")
    # col2.metric("Busiest hour", f"{hour_label(peak_hour)} - {hour_label((peak_hour + 1) % 24)}")
    

    #[MANUAL_CALC] AUGMENT
    # The original code displayed the busiest hour but did not
    # manually calculate the highest number of hourly pickups.
    # The revised code uses a loop to find the maximum pickup count
    # and compares the result with the Pandas max() method.
    # Example: if hourly pickup counts are 12, 25, and 18,
    # both the manual loop and Pandas return 25.

    hourly_counts = subset.groupby("Hour").size()

    highest = 0

    for count in hourly_counts:
        if count > highest:
            highest = count

    pandas_highest = hourly_counts.max()

    col1, col2, col3 = st.columns(3)
    col1.metric("Pickups in selection", f"{len(subset):,}")
    col2.metric("Busiest hour", f"{hour_label(peak_hour)} - {hour_label((peak_hour + 1) % 24)}")
    col3.metric("Peak hourly pickups", highest)

    with st.expander("Verify maximum calculation"):
        st.write("Manual maximum:", highest)
        st.write("Pandas maximum:", pandas_highest)
        st.write("Results match:", highest == pandas_highest)
        
    st.caption("Caution: this is a sample of pickups, so small bars can change "
               "a lot from one sample to the next. Look for the overall shape "
               "rather than exact counts.")


def question_2(df_all, df):
    """Question 2: Which days are busiest during the hours I plan to work?"""
    st.subheader("Question 2: Which days are busiest during my hours?")
    st.write("Pick the hours you plan to work. The chart compares the days of the week.")

    hours = st.slider("Working hours (24-hour clock)", 0, 23, (17, 21), key="q2_hours")
    start, end = hours
    st.caption(f"Showing pickups from {hour_label(start)} until the end of "
               f"the {hour_label(end)} hour.")

    subset = filter_data(df, hour_range=hours)
    if subset.empty:
        show_empty_warning("No pickups in that time window for the selected bases. "
                           "Try widening the hours or adding bases.")
        return

    # April 2014 has five Tuesdays and five Wednesdays but only four of every
    # other day, so raw totals would favor those two days. Dividing by the
    # number of dates for each weekday makes the comparison fair.
    totals = subset.groupby("Weekday").size().reindex(WEEKDAY_ORDER, fill_value=0)
    days_in_month = df_all.groupby("Weekday")["Date"].nunique().reindex(WEEKDAY_ORDER)
    avg_per_day = (totals / days_in_month).fillna(0)

    st.altair_chart(make_weekday_chart(avg_per_day), width="stretch")

    best_day = avg_per_day.idxmax()
    st.success(f"Busiest day for {hour_label(start)} to {hour_label(end)}: "
               f"**{best_day}** (about {avg_per_day.max():.1f} sampled pickups per day).")

    with st.expander("See pickups by weekday and time of day (ignores the hour slider)"):
        pivot = df.pivot_table(index="Weekday", columns="TimeBlock", values="Base",
                               aggfunc="count", fill_value=0, observed=False)
        st.dataframe(pivot.reindex(WEEKDAY_ORDER), width="stretch")
        st.caption("Each cell is the number of sampled pickups in that weekday and time block.")


def question_3(df):
    """Question 3: Where are pickups concentrated at those times?"""
    st.subheader("Question 3: Where are pickups concentrated?")
    st.write("Choose a time window and type of day to see where pickups cluster.")

    col1, col2 = st.columns(2)
    day_choice = col1.selectbox("Type of day", ["All days", "Weekdays only", "Weekends only"],
                                key="q3_daytype")
    layer_choice = col2.radio("Map style", ["Heatmap (density)", "Individual pickups"],
                              key="q3_layer")
    hours = st.slider("Time window (24-hour clock)", 0, 23, (17, 21), key="q3_hours")

    subset = filter_data(df, hour_range=hours)
    if day_choice == "Weekdays only":
        subset = subset[subset["DayType"] == "Weekday"]
    elif day_choice == "Weekends only":
        subset = subset[subset["DayType"] == "Weekend"]

    if subset.empty:
        show_empty_warning("No pickups match these settings, so the map is empty. "
                           "Try a longer time window or a different type of day.")
        return

    st.pydeck_chart(make_map(subset, layer_choice))

    if layer_choice == "Individual pickups":
        legend = " ".join(
            f"<span style='color: rgb({r},{g},{b}); font-weight: bold;'>&#9679; {base}</span>"
            for base, (r, g, b) in BASE_COLORS.items())
        st.markdown(f"Base colors: {legend}", unsafe_allow_html=True)
        st.caption("Hover over a dot to see its base and pickup time.")

    st.markdown("**Five busiest small areas in this selection**")
    st.dataframe(top_grid_squares(subset), width="stretch")
    st.caption("Areas are squares of about 1 km, identified by their rounded "
               "latitude and longitude.")


# ----------------------------------------------------------------------
# Main app
# ----------------------------------------------------------------------

def main():
    st.set_page_config(page_title="NYC Uber Pickups Explorer", layout="wide")
    st.title("NYC Uber Pickups Explorer")
    st.markdown(
        "**Who is this for?** A rideshare driver planning when and where to work "
        "in New York City. Use the tabs below to move through three connected "
        "questions: *when*, *which day*, and *where*.")

    df_all = load_data()

    # Sidebar filter that applies to every question.
    st.sidebar.header("Filters")
    all_bases = sorted(df_all["Base"].unique())
    chosen_bases = st.sidebar.multiselect("Dispatch bases", all_bases, default=all_bases)
    st.sidebar.caption("A base is the licensed dispatch company that handled the trip.")

    if not chosen_bases:
        st.warning("Select at least one dispatch base in the sidebar to begin.")
        st.stop()

    df = df_all[df_all["Base"].isin(chosen_bases)]

    with st.expander("About this data and how to interpret it"):
        st.write(
            f"- The data is a **sample of {len(df_all):,} Uber pickups** from "
            f"{df_all['Date'].min()} to {df_all['Date'].max()}.\n"
            "- It shows where and when trips **started**. It does not show "
            "earnings, trip length, or how many riders were left waiting.\n"
            "- Only one month (April 2014) and one company are included, so "
            "patterns may differ in other seasons or years.\n"
            "- A few pickups fall outside the five boroughs, so they may sit "
            "off the edge of the map view.")

    tab1, tab2, tab3 = st.tabs(["1. When?", "2. Which day?", "3. Where?"])
    with tab1:
        question_1(df)
    with tab2:
        question_2(df_all, df)
    with tab3:
        question_3(df)


main()

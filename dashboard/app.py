import os

import pandas as pd
import psycopg2
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Weather Analytics", page_icon="🌤️", layout="wide")


@st.cache_data(ttl=60)
def run_query(sql):
    """Run a SQL query and return the result as a table."""
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    cur = conn.cursor()
    cur.execute(sql)
    columns = [d[0] for d in cur.description]
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return pd.DataFrame(rows, columns=columns)


# 1. Data: window functions are calculated in SQL
df = run_query("""
    SELECT
        city, date, avg_temp, min_temp, max_temp,
        total_rain_mm, max_wind_kmh,
        ROUND(AVG(avg_temp) OVER (
            PARTITION BY city ORDER BY date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 1) AS avg_temp_7d,
        avg_temp - LAG(avg_temp) OVER (
            PARTITION BY city ORDER BY date) AS change_from_prev_day
    FROM weather_daily
    ORDER BY city, date
""")

number_columns = ["avg_temp", "min_temp", "max_temp", "total_rain_mm",
                  "max_wind_kmh", "avg_temp_7d", "change_from_prev_day"]
df[number_columns] = df[number_columns].astype(float)
df["date"] = pd.to_datetime(df["date"])

# 2. Title
st.title("🌤️ Weather Analytics Dashboard")
st.caption("Pipeline: Open-Meteo API → Python → PostgreSQL → SQL → Streamlit")

# 3. Sidebar filters
st.sidebar.header("Filters")
all_cities = sorted(df["city"].unique())
chosen = st.sidebar.multiselect("Cities", all_cities, default=all_cities)

min_date = df["date"].min().date()
max_date = df["date"].max().date()
date_range = st.sidebar.date_input(
    "Date range", value=(min_date, max_date),
    min_value=min_date, max_value=max_date)

if len(date_range) != 2:
    st.info("Pick an end date in the sidebar.")
    st.stop()
start, end = date_range

metric_labels = {
    "Average temperature (°C)": "avg_temp",
    "Max temperature (°C)": "max_temp",
    "Min temperature (°C)": "min_temp",
    "Rain (mm)": "total_rain_mm",
    "Max wind (km/h)": "max_wind_kmh",
}
metric_name = st.sidebar.selectbox("Metric for the trend chart",
                                   list(metric_labels))
metric = metric_labels[metric_name]

filtered = df[
    df["city"].isin(chosen)
    & (df["date"] >= pd.Timestamp(start))
    & (df["date"] <= pd.Timestamp(end))
]
if filtered.empty:
    st.warning("No data for these filters. Change the cities or dates.")
    st.stop()

# 4. Key numbers
hottest = filtered.loc[filtered["max_temp"].idxmax()]
coldest = filtered.loc[filtered["min_temp"].idxmin()]
rain_by_city = filtered.groupby("city")["total_rain_mm"].sum()
windiest = filtered.loc[filtered["max_wind_kmh"].idxmax()]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Hottest reading", f"{hottest['max_temp']:.1f} °C",
          hottest["city"], delta_color="off")
c2.metric("Coldest reading", f"{coldest['min_temp']:.1f} °C",
          coldest["city"], delta_color="off")
c3.metric("Rainiest city", rain_by_city.idxmax(),
          f"{rain_by_city.max():.1f} mm", delta_color="off")
c4.metric("Windiest day", f"{windiest['max_wind_kmh']:.1f} km/h",
          windiest["city"], delta_color="off")

st.caption(f"{filtered['date'].nunique()} days, {len(chosen)} cities, "
           f"{len(filtered)} daily rows")

# 5. Tabs
tab1, tab2, tab3, tab4 = st.tabs(
    ["📈 Trends", "🏙️ Compare cities", "🔥 Extremes", "📋 Data"])

with tab1:
    st.subheader(metric_name + " per day")
    st.line_chart(filtered.pivot(index="date", columns="city", values=metric))

    st.subheader("Average temperature: 7-day rolling average")
    st.caption("Smooths out day-to-day noise. Calculated in SQL with "
               "AVG() OVER (... ROWS BETWEEN 6 PRECEDING AND CURRENT ROW).")
    st.line_chart(filtered.pivot(index="date", columns="city",
                                 values="avg_temp_7d"))

with tab2:
    summary = filtered.groupby("city").agg(
        avg_temp=("avg_temp", "mean"),
        hottest=("max_temp", "max"),
        coldest=("min_temp", "min"),
        total_rain_mm=("total_rain_mm", "sum"),
        max_wind_kmh=("max_wind_kmh", "max"),
    ).round(1)
    st.subheader("City summary")
    st.dataframe(summary, width="stretch")

    left, right = st.columns(2)
    left.subheader("Average temperature (°C)")
    left.bar_chart(summary["avg_temp"])
    right.subheader("Total rain (mm)")
    right.bar_chart(summary["total_rain_mm"])

with tab3:
    cols = ["city", "date", "max_temp", "min_temp", "total_rain_mm"]
    left, right = st.columns(2)

    left.subheader("Top 10 hottest days")
    left.dataframe(filtered.nlargest(10, "max_temp")[cols],
                   width="stretch", hide_index=True)

    right.subheader("Top 10 rainiest days")
    right.dataframe(filtered.nlargest(10, "total_rain_mm")[cols],
                    width="stretch", hide_index=True)

    st.subheader("Biggest day-to-day temperature swings")
    st.caption("Calculated in SQL with LAG(): today minus the previous row.")
    swings = filtered.assign(
        abs_change=filtered["change_from_prev_day"].abs())
    st.dataframe(
        swings.nlargest(10, "abs_change")[
            ["city", "date", "avg_temp", "change_from_prev_day"]],
        width="stretch", hide_index=True)

with tab4:
    st.subheader("Daily data")
    st.dataframe(filtered, width="stretch", hide_index=True)
    st.download_button("Download as CSV",
                       filtered.to_csv(index=False),
                       "weather_filtered.csv", "text/csv")
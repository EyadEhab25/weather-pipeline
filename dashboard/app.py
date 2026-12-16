import os

import pandas as pd
import psycopg2
import streamlit as st
from dotenv import load_dotenv

load_dotenv()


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


# 1. Get the data from PostgreSQL
df = run_query("""
    SELECT city, date, avg_temp, min_temp, max_temp,
           total_rain_mm, max_wind_kmh
    FROM weather_daily
    ORDER BY city, date
""")

# Postgres NUMERIC arrives as Decimal, so convert to normal numbers
number_columns = ["avg_temp", "min_temp", "max_temp",
                  "total_rain_mm", "max_wind_kmh"]
df[number_columns] = df[number_columns].astype(float)
df["date"] = pd.to_datetime(df["date"])

# 2. Page title
st.title("Weather Analytics Dashboard")
st.caption("Data from Open-Meteo, loaded by my Python and PostgreSQL pipeline")

# 3. Sidebar: let the user choose cities
all_cities = sorted(df["city"].unique())
chosen = st.sidebar.multiselect("Cities", all_cities, default=all_cities)

filtered = df[df["city"].isin(chosen)]
if filtered.empty:
    st.warning("Choose at least one city in the sidebar.")
    st.stop()

# 4. Key numbers
hottest = filtered.loc[filtered["max_temp"].idxmax()]
coldest = filtered.loc[filtered["min_temp"].idxmin()]

col1, col2, col3 = st.columns(3)
col1.metric("Days of data", filtered["date"].nunique())
col2.metric("Hottest reading",
            f"{hottest['max_temp']} °C", hottest["city"])
col3.metric("Coldest reading",
            f"{coldest['min_temp']} °C", coldest["city"])

# 5. Chart: average temperature over time
st.subheader("Average temperature per day")
temp_table = filtered.pivot(index="date", columns="city", values="avg_temp")
st.line_chart(temp_table)

# 6. Chart: total rain per city
st.subheader("Total rain per city (mm)")
rain = filtered.groupby("city")["total_rain_mm"].sum()
st.bar_chart(rain)

# 7. The raw table
st.subheader("Daily data")
st.dataframe(filtered, use_container_width=True)
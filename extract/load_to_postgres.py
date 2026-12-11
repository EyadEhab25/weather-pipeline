import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def load_csv():
    """Read the CSV and insert rows into weather_hourly (no duplicates)."""
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    cur = conn.cursor()

    df = pd.read_csv("data/weather_all_cities.csv")
    print("Rows in CSV:", len(df))

    sql = """
        INSERT INTO weather_hourly
            (city, time, temperature_2m, precipitation, wind_speed_10m)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (city, time) DO NOTHING
    """

    for row in df.itertuples(index=False):
        cur.execute(sql, (row.city, row.time, row.temperature_2m,
                          row.precipitation, row.wind_speed_10m))

    conn.commit()

    cur.execute("SELECT COUNT(*) FROM weather_hourly")
    print("Rows in table:", cur.fetchone()[0])

    cur.close()
    conn.close()


if __name__ == "__main__":
    load_csv()
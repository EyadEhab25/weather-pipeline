import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()  # reads the .env file

# 1. Connect to the database
conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
)
cur = conn.cursor()

# 2. Read the CSV
df = pd.read_csv("data/weather_all_cities.csv")
print("Rows in CSV:", len(df))

# 3. Insert each row (skip it if it already exists)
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

# 4. Check how many rows are in the table
cur.execute("SELECT COUNT(*) FROM weather_hourly")
print("Rows in table:", cur.fetchone()[0])

cur.close()
conn.close()
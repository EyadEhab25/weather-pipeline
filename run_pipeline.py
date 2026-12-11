import os
import sys
from datetime import date, timedelta

import psycopg2
from dotenv import load_dotenv

from extract.download_weather import download_all
from extract.load_to_postgres import load_csv

load_dotenv()


def build_daily():
    """Run the SQL file that rebuilds the weather_daily table."""
    with open("sql/02_build_daily.sql") as f:
        sql_text = f.read()

    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    cur = conn.cursor()
    cur.execute(sql_text)
    conn.commit()

    cur.execute("SELECT COUNT(*) FROM weather_daily")
    print("Rows in weather_daily:", cur.fetchone()[0])

    cur.close()
    conn.close()


def main():
    # Archive data lags a few days, so we use a window ending 5 days ago
    end = date.today() - timedelta(days=5)
    start = end - timedelta(days=2)
    start_date, end_date = start.isoformat(), end.isoformat()

    print("=== Step 1/3: Download ===")
    download_all(start_date, end_date)

    print("=== Step 2/3: Load ===")
    load_csv()

    print("=== Step 3/3: Build daily summary ===")
    build_daily()

    print("Pipeline finished successfully")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("PIPELINE FAILED:", error)
        sys.exit(1)
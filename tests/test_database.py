import os

import psycopg2
import pytest
from dotenv import load_dotenv

load_dotenv()


@pytest.fixture
def cur():
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
        )
    except psycopg2.OperationalError:
        pytest.skip("Database is not available")
    cursor = conn.cursor()
    yield cursor
    cursor.close()
    conn.close()


def test_daily_table_has_one_row_per_city_per_day(cur):
    cur.execute("""
        SELECT city, date, COUNT(*) FROM weather_daily
        GROUP BY city, date HAVING COUNT(*) > 1
    """)
    assert cur.fetchall() == []


def test_average_temperature_is_between_min_and_max(cur):
    cur.execute("""
        SELECT COUNT(*) FROM weather_daily
        WHERE avg_temp < min_temp OR avg_temp > max_temp
    """)
    assert cur.fetchone()[0] == 0


def test_every_daily_row_comes_from_24_hourly_rows(cur):
    cur.execute("SELECT COUNT(*) FROM weather_hourly")
    hourly = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM weather_daily")
    daily = cur.fetchone()[0]
    assert hourly == daily * 24
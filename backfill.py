import sys
from datetime import date, timedelta

from extract.download_weather import download_all
from extract.load_to_postgres import load_csv
from run_pipeline import build_daily


def main(days=365):
    end = date.today() - timedelta(days=5)
    start = end - timedelta(days=days - 1)
    print(f"Backfill from {start} to {end}")
    download_all(start.isoformat(), end.isoformat())
    load_csv()
    build_daily()


if __name__ == "__main__":
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 365
    main(days)
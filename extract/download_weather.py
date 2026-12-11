import requests
import pandas as pd

URL = "https://archive-api.open-meteo.com/v1/archive"

CITIES = [
    {"city": "cairo", "latitude": 30.0444, "longitude": 31.2357},
    {"city": "london", "latitude": 51.5074, "longitude": -0.1278},
    {"city": "new_york", "latitude": 40.7128, "longitude": -74.0060},
    {"city": "tokyo", "latitude": 35.6762, "longitude": 139.6503},
    {"city": "sydney", "latitude": -33.8688, "longitude": 151.2093},
]


def fetch_city(city, latitude, longitude, start_date, end_date):
    """Download hourly weather for one city and return a table."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": "temperature_2m,precipitation,wind_speed_10m",
        "timezone": "UTC",
    }
    response = requests.get(URL, params=params)
    response.raise_for_status()
    data = response.json()

    df = pd.DataFrame(data["hourly"])
    df.insert(0, "city", city)
    return df


def download_all(start_date, end_date):
    """Download all cities for the date range and save a CSV."""
    all_tables = []
    failed = []

    for c in CITIES:
        print("Downloading", c["city"], "...")
        try:
            df = fetch_city(c["city"], c["latitude"], c["longitude"],
                            start_date, end_date)
            all_tables.append(df)
        except Exception as error:
            print("  FAILED:", c["city"], "-", error)
            failed.append(c["city"])

    if failed:
        raise RuntimeError(f"Cities failed: {failed}")

    combined = pd.concat(all_tables, ignore_index=True)
    combined.to_csv("data/weather_all_cities.csv", index=False)
    print("Saved", len(combined), "rows to data/weather_all_cities.csv")


if __name__ == "__main__":
    download_all("2026-11-20", "2026-11-22")
import requests
import pandas as pd

url = "https://archive-api.open-meteo.com/v1/archive"

params = {
    "latitude": 30.0444,
    "longitude": 31.2357,
    "start_date": "2026-11-20",
    "end_date": "2026-11-22",
    "hourly": "temperature_2m,precipitation,wind_speed_10m",
    "timezone": "UTC",
}

response = requests.get(url, params=params)
print("Status code:", response.status_code)


data = response.json()
print(data.keys())
print(data["hourly"].keys())


df = pd.DataFrame(data["hourly"])
print(df.head(10))
print("Total rows:", len(df))

df.insert(0, "city", "cairo")
df.to_csv("data/cairo_weather.csv", index=False)
print("Saved to data/cairo_weather.csv")
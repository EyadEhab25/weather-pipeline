import pandas as pd
import pytest
import requests

from extract import download_weather
from extract.download_weather import download_all, fetch_city


class FakeResponse:
    """Pretends to be the answer from Open-Meteo."""

    def __init__(self, fail=False):
        self.fail = fail

    def raise_for_status(self):
        if self.fail:
            raise requests.HTTPError("500 Server Error")

    def json(self):
        return {
            "hourly": {
                "time": ["2026-11-20T00:00", "2026-11-20T01:00"],
                "temperature_2m": [17.2, 16.8],
                "precipitation": [0.0, 0.1],
                "wind_speed_10m": [10.0, 12.5],
            }
        }


def test_fetch_city_returns_correct_table(monkeypatch):
    # Replace the real internet call with our fake one
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: FakeResponse())

    df = fetch_city("cairo", 30.04, 31.23, "2026-11-20", "2026-11-20")

    assert list(df.columns) == ["city", "time", "temperature_2m",
                                "precipitation", "wind_speed_10m"]
    assert len(df) == 2
    assert (df["city"] == "cairo").all()


def test_fetch_city_raises_on_http_error(monkeypatch):
    monkeypatch.setattr(requests, "get",
                        lambda *args, **kwargs: FakeResponse(fail=True))

    with pytest.raises(requests.HTTPError):
        fetch_city("cairo", 30.04, 31.23, "2026-11-20", "2026-11-20")


def test_download_all_stops_when_a_city_fails(monkeypatch):
    def always_fail(*args, **kwargs):
        raise RuntimeError("no internet")

    monkeypatch.setattr(download_weather, "fetch_city", always_fail)

    with pytest.raises(RuntimeError):
        download_all("2026-11-20", "2026-11-22")


def test_download_all_saves_csv(monkeypatch, tmp_path):
    # Work inside a temporary folder so we never touch your real data
    (tmp_path / "data").mkdir()
    monkeypatch.chdir(tmp_path)

    def fake_fetch(city, *args, **kwargs):
        return pd.DataFrame({"city": [city, city],
                             "time": ["t1", "t2"],
                             "temperature_2m": [1.0, 2.0]})

    monkeypatch.setattr(download_weather, "fetch_city", fake_fetch)

    download_all("2026-11-20", "2026-11-22")

    saved = pd.read_csv(tmp_path / "data" / "weather_all_cities.csv")
    assert len(saved) == 10   # 5 cities x 2 fake rows
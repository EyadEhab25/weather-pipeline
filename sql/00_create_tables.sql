CREATE TABLE IF NOT EXISTS weather_hourly (
    city             TEXT        NOT NULL,
    time             TIMESTAMP   NOT NULL,
    temperature_2m   NUMERIC,
    precipitation    NUMERIC,
    wind_speed_10m   NUMERIC,
    PRIMARY KEY (city, time)
);
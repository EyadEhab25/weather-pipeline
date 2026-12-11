DROP TABLE IF EXISTS weather_daily;

CREATE TABLE weather_daily AS
SELECT
    city,
    time::date                         AS date,
    ROUND(AVG(temperature_2m), 1)      AS avg_temp,
    MIN(temperature_2m)                AS min_temp,
    MAX(temperature_2m)                AS max_temp,
    ROUND(SUM(precipitation), 1)       AS total_rain_mm,
    ROUND(MAX(wind_speed_10m), 1)      AS max_wind_kmh
FROM weather_hourly
GROUP BY city, time::date;
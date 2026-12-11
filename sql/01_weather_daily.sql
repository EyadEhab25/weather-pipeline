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
SELECT * FROM weather_daily ORDER BY city, date;

SELECT
    city,
    date,
    avg_temp,
    LAG(avg_temp) OVER (PARTITION BY city ORDER BY date)            AS prev_day_temp,
    avg_temp - LAG(avg_temp) OVER (PARTITION BY city ORDER BY date) AS change_from_prev_day
FROM weather_daily
ORDER BY city, date;

SELECT
    city,
    date,
    max_temp,
    RANK() OVER (PARTITION BY date ORDER BY max_temp DESC) AS hottest_rank
FROM weather_daily
ORDER BY date, hottest_rank;
# Weather Analytics Pipeline

[Dashboard](docs/dashboard_trends.png)

An end-to-end data pipeline that downloads hourly weather data for 5 cities,
stores it in PostgreSQL, summarizes it with SQL, and shows it in a dashboard.

## Architecture

```
Open-Meteo API -> Python (extract) -> CSV -> PostgreSQL (raw) -> SQL (daily summary) -> Streamlit dashboard
                       ^ orchestrated by run_pipeline.py, scheduled with Windows Task Scheduler
```

## Tech stack

Python, pandas, requests, PostgreSQL, SQL (window functions), Streamlit, pytest, Git

## What it does

1. **Extract:** downloads hourly temperature, rain, and wind for 5 cities from the Open-Meteo API, with error handling per city.
2. **Load:** inserts rows into PostgreSQL using a primary key and `ON CONFLICT DO NOTHING`, so re-running never creates duplicates (idempotent).
3. **Transform:** `weather_daily` is rebuilt with SQL (`GROUP BY`, `AVG/MIN/MAX/SUM`). Window functions (`LAG`, `RANK`) compare days and rank cities.
4. **Orchestrate:** `run_pipeline.py` runs the steps in order and exits with an error code if any step fails. A scheduled task runs it daily.
5. **Serve:** a Streamlit dashboard shows trends, rainfall, and a city filter.
6. **Test:** 7 pytest tests cover the download logic (mocked API) and data quality checks on the database.

## Design decisions

- **Idempotent loads:** pipelines fail and get re-run, so duplicates must be impossible.
- **Fail loudly:** if any city fails to download, the pipeline stops instead of loading partial data.
- **Secrets in `.env`:** credentials are never committed.
- **Archive lag:** the archive API is a few days behind, so the pipeline uses a window ending 5 days ago.

## How to run

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
```

1. Install PostgreSQL and create a database named `weather`.
2. Create the `weather_hourly` table (see `sql/00_create_tables.sql`).
3. Create a `.env` file:
   ```
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=weather
   DB_USER=postgres
   DB_PASSWORD=your_password
   ```
4. Run the pipeline: `py run_pipeline.py`
5. Start the dashboard: `py -m streamlit run dashboard\app.py`
6. Run tests: `py -m pytest -v`

## Limitations and next steps

- Scheduling uses Windows Task Scheduler, which has no retries or dashboard. Next step: Airflow with Docker.
- Only 5 cities and a rolling 3-day window. Next step: more cities and a historical backfill.
- Transformations are plain SQL files. Next step: dbt models with tests.
- Cloud deployment (BigQuery, Terraform) is planned.

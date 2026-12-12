@echo off
cd /d C:\Users\OoN-Training\Desktop\weather-pipeline
call .venv\Scripts\activate.bat
py run_pipeline.py >> logs\pipeline.log 2>&1
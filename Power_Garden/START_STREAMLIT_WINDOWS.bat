@echo off
cd /d "%~dp0"
title Power Garden - Streamlit
where py >nul 2>nul
if errorlevel 1 (
    python -m streamlit run app.py
) else (
    py -3 -m streamlit run app.py
)
echo.
echo If Streamlit is missing, run: py -3 -m pip install -r requirements.txt
pause

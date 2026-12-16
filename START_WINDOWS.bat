@echo off
cd /d "%~dp0"
title Steady Flow Lab - Power Garden v4
where py >nul 2>nul
if errorlevel 1 (
    python launch.py
) else (
    py -3 launch.py
)
echo.
pause

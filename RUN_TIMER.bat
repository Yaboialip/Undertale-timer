@echo off
title Undertale Shutdown Timer
echo * Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo * ERROR: Python not found!
    echo * Please install Python from https://python.org
    echo * Make sure to check "Add Python to PATH" during install.
    pause
    exit /b 1
)
echo * Installing dependencies...
pip install pygame opencv-python -q
echo * Starting timer...
python undertale_shutdown_timer.py
pause

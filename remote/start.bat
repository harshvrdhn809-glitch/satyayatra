@echo off
title My Remote
cd /d "%~dp0"
where python >nul 2>nul || (echo Python not found. Install it: winget install Python.Python.3.12 & pause & exit /b)
echo Checking packages...
python -m pip install -q --disable-pip-version-check -r requirements.txt
python start.py
pause

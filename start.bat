@echo off
cd /d "%~dp0"
set "PYTHON_CMD="
where py >nul 2>nul && set "PYTHON_CMD=py"
if not defined PYTHON_CMD where python >nul 2>nul && set "PYTHON_CMD=python"
if not defined PYTHON_CMD where python3 >nul 2>nul && set "PYTHON_CMD=python3"
if not defined PYTHON_CMD (
  echo Python was not found. Install Python 3 from https://www.python.org/downloads/ and enable "Add python.exe to PATH".
  echo Then close and reopen this window and run start.bat again.
  pause
  exit /b 1
)
%PYTHON_CMD% -m pip install -r requirements.txt
if errorlevel 1 (echo Could not install Flask. Check your internet connection and try again.& pause & exit /b 1)
%PYTHON_CMD% app.py
pause

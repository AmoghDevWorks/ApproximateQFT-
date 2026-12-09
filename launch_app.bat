@echo off
cd /d "%~dp0"
set PYTHONNOUSERSITE=1
if not exist ".venv\Scripts\streamlit.exe" (
    echo Virtual environment not found in "%~dp0.venv".
    echo Please create it and install requirements.txt first.
    pause
    exit /b 1
)
".venv\Scripts\streamlit.exe" run app.py
if errorlevel 1 pause

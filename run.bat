@echo off
cls
echo =========================================
echo MLB The Show 25 Bot V2
echo =========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python 3 not found!
    echo Install from https://www.python.org/
    pause
    exit /b 1
)

echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting bot...
python run.py

pause

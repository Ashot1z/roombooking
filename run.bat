@echo off
cd /d "%~dp0"

echo === Meeting Room Booking ===
echo.

REM 1. Install dependencies on first run
python -c "import django" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install "Django>=5,<6" pillow
)

REM 2. Apply migrations
echo Applying migrations...
python manage.py migrate --noinput

REM 3. Demo data (idempotent, safe to run every time)
python manage.py seed_demo

REM 4. Start the server on port 5111
echo.
echo Server started: http://127.0.0.1:5111/
echo Stop: Ctrl+C or close this window
echo.
python manage.py runserver 127.0.0.1:5111

pause
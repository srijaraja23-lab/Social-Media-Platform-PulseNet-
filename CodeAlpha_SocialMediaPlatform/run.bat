@echo off
title CodeAlpha Social Media Platform Launcher
echo ========================================================
echo   PulseNet - CodeAlpha Task 2 (Social Media Platform)
echo ========================================================
echo.
cd /d "%~dp0"

echo [1/4] Installing dependencies...
python -m pip install -r requirements.txt
echo.

echo [2/4] Preparing database migrations...
python manage.py makemigrations social
python manage.py migrate
echo.

echo [3/4] Seeding sample users, posts, comments and likes...
python manage.py seed_social
echo.

echo [4/4] Starting Django development server...
echo Open http://127.0.0.1:8000 in your browser!
python manage.py runserver
pause

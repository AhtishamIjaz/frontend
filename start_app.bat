@echo off
title Inner House AI Launcher
echo ===================================
echo Inner House Image Detection System
echo ===================================
echo.

:: 1. Activate Virtual Environment if exists
if exist ".venv\Scripts\activate.bat" (
    echo [Info] Activating Virtual Environment...
    call .venv\Scripts\activate.bat
) else (
    echo [Info] No .venv found, creating one...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    echo [Info] Installing dependencies...
)

:: Ensure FastAPI deps are installed
echo [Info] Checking dependencies...
pip install -r requirements.txt

:: 2. Start Backend
echo.
echo [1/2] Starting FastAPI Backend on port 8000...
:: Using 'cmd /k' keeps the window open so you can see errors
start "FastAPI Backend" cmd /k "uvicorn main:app --reload --host 0.0.0.0 --port 8000"

:: 3. Start Frontend
echo.
echo [2/2] Starting Frontend Server on port 5500...
start "Frontend Server" cmd /k "python -m http.server 5500"

:: 4. Open Browser
timeout /t 3 /nobreak >nul
start http://127.0.0.1:5500

echo.
echo App started! 
echo - Backend: http://127.0.0.1:8000/docs
echo - Frontend: http://127.0.0.1:5500/index.html
echo.
echo IF YOU SEE ERRORS, CHECK THE 'FastAPI Backend' WINDOW
pause

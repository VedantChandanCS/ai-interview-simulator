@echo off
REM AI Interview Simulator - Quick Start Script for Windows
REM This script sets up and runs the system locally

echo.
echo ========================================
echo  AI Mock Interview Simulator - Quick Start
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.9+ and add to PATH.
    pause
    exit /b 1
)

echo [1/5] Checking Python installation...
python --version
echo.

REM Check for venv
if not exist ".venv" (
    echo [2/5] Creating virtual environment...
    python -m venv .venv
) else (
    echo [2/5] Virtual environment already exists.
)
echo.

REM Activate venv and install deps
echo [3/5] Installing dependencies...
call .venv\Scripts\activate.bat
pip install -q fastapi uvicorn[standard] pydantic python-multipart numpy scipy librosa soundfile
echo Dependencies installed.
echo.

REM Check ffmpeg
echo [4/5] Checking for ffmpeg (required for Whisper)...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo WARNING: ffmpeg not found. Install with: choco install ffmpeg
    echo Continuing without Whisper support (will use placeholder transcripts).
) else (
    echo ffmpeg found. Whisper will be available.
)
echo.

REM Start servers
echo [5/5] Starting servers...
echo.
echo Starting FastAPI backend on http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo.
echo Starting Frontend on http://localhost:3000
echo.
echo Press Ctrl+C to stop both servers.
echo.

REM In a real scenario, we'd open two terminals, but for simplicity:
cd backend
start "" ..\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --reload --port 8000

cd ..
timeout /t 2 /nobreak >nul
start "" python -m http.server 3000 --directory frontend

echo.
echo ✓ System is starting...
echo ✓ Open browser to: http://localhost:3000
echo.
echo To stop: Close both terminal windows or press Ctrl+C
pause

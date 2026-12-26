@echo off
REM WhoMadeThisPic - One-click launcher
REM Activates venv, installs deps, starts server, opens browser

:START
SETLOCAL

REM Check if venv exists, create if needed
IF NOT EXIST "venv" (
    echo Creating virtual environment...
    python -m venv venv
    IF ERRORLEVEL 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat
IF ERRORLEVEL 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

REM Install/update requirements
echo Installing/updating dependencies...
pip install -r requirements.txt
IF ERRORLEVEL 1 (
    echo WARNING: pip install had some issues, but continuing...
    pause
)

REM Ensure project root is current directory
CD /D %~dp0

REM Start FastAPI server in background
echo Starting FastAPI server...
start /B python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --log-level warning

REM Wait a moment for server to start
timeout /t 3 /nobreak >nul

REM Open browser to frontend (file:/// protocol so it works instantly without static file mounting)
echo Opening frontend in browser...
start "" "frontend\index.html"

echo.
echo WhoMadeThisPic backend is running at http://127.0.0.1:8000
echo Frontend opened locally from frontend\index.html
echo.

:WAIT
echo Press any key to close this window...
pause >nul

ENDLOCAL
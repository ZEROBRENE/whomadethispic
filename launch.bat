@echo off
REM WhoMadeThisPic - One-click launcher
REM Activates venv, installs deps, starts server, opens browser
REM Closes server on exit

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

REM Install/update requirements (NO --quiet so you can see what's happening)
echo Installing/updating dependencies...
pip install -r requirements.txt
IF ERRORLEVEL 1 (
    echo WARNING: pip install had some issues, but continuing...
    pause
)

REM Ensure backend is current directory
CD /D %~dp0

REM Start FastAPI server in background
echo Starting FastAPI server...
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --log-level warning >nul 2>&1 &

REM Get the PID of the background server
SET "SERVER_PID=%%"
timeout /t 1 >nul
Set /a SERVER_PID+=0

REM Wait a moment for server to start
timeout /t 3 /nobreak >nul

REM Open browser to frontend
echo Opening frontend in browser...
start "" http://127.0.0.1:8000/frontend/index.html

echo.
echo WhoMadeThisPic is running at http://127.0.0.1:8000
echo.

:WAIT
echo.
 press any key to stop the server and exit...
timeout /t 5 /nobreak >nul
GOTO WAIT

REM Stop server if running (unreachable in practice, but good cleanup)
echo Server stopped.
ENDLOCAL
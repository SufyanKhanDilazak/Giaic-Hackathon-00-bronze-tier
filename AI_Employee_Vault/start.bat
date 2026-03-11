@echo off
REM Quick start script for AI Employee (Bronze Tier) - Windows
REM This script starts the orchestrator in daemon mode

echo ============================================
echo AI Employee - Starting...
echo ============================================

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

REM Start orchestrator in daemon mode
python scripts\orchestrator.py --daemon --interval 30

echo.
echo Orchestrator stopped.
pause

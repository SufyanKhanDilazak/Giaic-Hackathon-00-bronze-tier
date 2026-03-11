@echo off
REM Setup script for AI Employee (Bronze Tier) - Windows
REM Run this script to set up the environment

echo ============================================
echo AI Employee - Bronze Tier Setup (Windows)
echo ============================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.8+ from python.org
    exit /b 1
)
echo [OK] Python found

REM Check Claude Code installation
claude --version >nul 2>&1
if errorlevel 1 (
    echo WARNING: Claude Code not found. Install with: npm install -g @anthropic/claude-code
) else (
    echo [OK] Claude Code found
)

REM Create virtual environment (optional but recommended)
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

REM Activate virtual environment and install dependencies
echo Installing Python dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt
echo [OK] Dependencies installed

REM Copy .env.example to .env if not exists
if not exist ".env" (
    copy .env.example .env
    echo [OK] Created .env file - please edit with your settings
) else (
    echo [OK] .env file already exists
)

REM Check Node.js for MCP servers
node --version >nul 2>&1
if errorlevel 1 (
    echo WARNING: Node.js not found. Install from nodejs.org for MCP server support
) else (
    echo [OK] Node.js found
    echo Installing MCP filesystem server...
    npx -y @modelcontextprotocol/server-filesystem --help >nul 2>&1
    echo [OK] MCP server ready
)

echo.
echo ============================================
echo Setup Complete!
echo ============================================
echo.
echo Next steps:
echo 1. Edit .env file with your settings
echo 2. Open this vault in Obsidian
echo 3. Run: python scripts\orchestrator.py --status
echo 4. Drop files in Inbox\ folder to test
echo.
echo For more help, see README.md
echo ============================================

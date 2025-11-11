@echo off
echo ====================================
echo Starting Beacon Backend Server
echo ====================================
echo.

:: Check if virtual environment exists
if not exist "venv" (
    echo ERROR: Virtual environment not found
    echo Please run setup.bat first
    pause
    exit /b 1
)

:: Activate virtual environment
call venv\Scripts\activate.bat

:: Check if .env exists
if not exist ".env" (
    echo WARNING: .env file not found
    echo Creating from .env.example...
    copy .env.example .env
    echo.
    echo Please edit .env file and add your ANTHROPIC_API_KEY
    pause
)

:: Run the server
echo Starting FastAPI server...
echo.
python main.py

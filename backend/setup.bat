@echo off
echo ====================================
echo Beacon Backend Setup
echo ====================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo Python found!
python --version
echo.

:: Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

:: Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

:: Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip
echo.

:: Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
echo.

:: Check if .env exists
if not exist ".env" (
    echo Creating .env from .env.example...
    copy .env.example .env
    echo.
    echo ====================================
    echo IMPORTANT: Edit .env file and add your ANTHROPIC_API_KEY
    echo ====================================
    echo.
)

echo.
echo ====================================
echo Setup Complete!
echo ====================================
echo.
echo To run the server:
echo 1. Activate virtual environment: venv\Scripts\activate
echo 2. Edit .env file with your API key
echo 3. Run: python main.py
echo.
pause

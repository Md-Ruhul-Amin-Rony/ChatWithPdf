@echo off
echo ============================================
echo Chat with PDF - Backend Startup Script
echo ============================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate

REM Check if requirements are installed
echo Checking dependencies...
pip list | find "fastapi" >nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

REM Check if .env file exists
if not exist ".env" (
    echo.
    echo WARNING: .env file not found!
    echo Please create a .env file from .env.example and add your OpenAI API key
    echo.
    echo Creating .env file from template...
    copy .env.example .env
    echo.
    echo IMPORTANT: Edit .env and add your OPENAI_API_KEY before continuing!
    echo Press any key when ready...
    pause >nul
)

echo.
echo Starting backend server...
echo Backend will run on http://localhost:8000
echo.
python main.py

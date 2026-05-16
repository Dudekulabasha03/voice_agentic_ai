@echo off
echo Starting Project JARVIS...

if not exist venv (
    echo Error: Virtual environment not found. Please run setup.bat first.
    pause
    exit /b
)

call venv\Scripts\activate
python main.py

pause

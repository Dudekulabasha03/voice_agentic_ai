@echo off
echo Setting up Project JARVIS...

echo [1/3] Creating Python Virtual Environment...
python -m venv venv

echo [2/3] Activating Virtual Environment and Installing Dependencies...
call venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt

echo [3/3] Setting up environment variables...
if not exist .env (
    copy .env.template .env
    echo .env file created! Please open it and add your GROQ_API_KEY and other credentials.
) else (
    echo .env file already exists.
)

echo.
echo ==========================================
echo Setup Complete! 
echo Edit '.env' file to add your API keys.
echo You can now run the app by double-clicking "run.bat"
echo ==========================================
pause

@echo off
rem Start the API server in background (no console window).
cd /d %~dp0

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] .venv not found. Run: python -m venv .venv  then pip install -r requirements.txt
    pause
    exit /b 1
)

powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath '.venv\Scripts\python.exe' -ArgumentList '-m','uvicorn','app.main:app','--host','0.0.0.0','--port','8000' -WorkingDirectory '%CD%' -WindowStyle Hidden"

echo Server started in background (no window).
echo Wait about 10 seconds, then open http://127.0.0.1:8000/docs
echo To stop it, run stop.bat
ping -n 4 127.0.0.1 >nul

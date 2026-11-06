@echo off
rem Stop the background server started by start-hidden.bat
cd /d %~dp0
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0stop.ps1"
ping -n 3 127.0.0.1 >nul

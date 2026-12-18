@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================
echo  Vijay Electronics - School Bell Local Preview
echo ======================================================
echo Building latest website into dist/...
python build.py
if errorlevel 1 (
  echo Build failed! Check Python installation.
  pause
  exit /b 1
)
echo Starting local preview server (supports subdirectory basePath)...
python scripts\preview_server.py --port 8080
pause

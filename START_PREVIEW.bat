@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================
echo  Vijay Electronics - School Bell Local Preview
echo ======================================================
echo Building latest preview into dist/...
python build.py
if errorlevel 1 (
  echo Build failed! Check Python installation.
  pause
  exit /b 1
)
echo Starting local web server at http://127.0.0.1:8080/
echo Close this window to stop preview server.
start "" "http://127.0.0.1:8080/"
python -m http.server 8080 --directory dist

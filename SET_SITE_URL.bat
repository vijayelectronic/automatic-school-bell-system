@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================
echo  Vijay Electronics - Set Repository & Site URL
echo ======================================================
python publish.py %*
if errorlevel 1 (
  echo Configuration cancelled or failed.
  pause
  exit /b 1
)
python verify.py
pause

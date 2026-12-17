@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================
echo  Change Domain / Hosting Provider / Repository URL
echo ======================================================
python publish.py
if errorlevel 1 (
  echo Domain update failed or cancelled.
  pause
  exit /b 1
)
python verify.py
pause

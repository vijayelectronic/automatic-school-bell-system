@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================
echo  Backup Website Source & Create Clean Release ZIPs
echo ======================================================
python scripts\package_release.py
if errorlevel 1 (
  echo Backup ZIP failed!
  pause
  exit /b 1
)
echo Backup packages saved inside _releases\
pause

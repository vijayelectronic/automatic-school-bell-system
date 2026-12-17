@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Building complete website into dist/...
python build.py %*
if errorlevel 1 (
  echo Build FAILED!
  pause
  exit /b 1
)
echo Build complete! Output is inside dist\
pause

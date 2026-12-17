@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================
echo  Vijay Electronics - Add New Gallery Image
echo ======================================================
set /p imgfile=Full path to image file (.jpg/.png/.webp): 
set /p imgid=Short English ID (no spaces, e.g. school-hall-1): 
set /p althi=Hindi ALT description (required): 
set /p caphi=Hindi Caption (Enter to use ALT): 
python scripts\manage_assets.py add-image --file "%imgfile%" --id "%imgid%" --alt-hi "%althi%" --caption-hi "%caphi%"
if errorlevel 1 (
  echo Failed to add image!
  pause
  exit /b 1
)
python verify.py
pause

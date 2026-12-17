@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================
echo  Deploy to Authorized GitHub Repository
echo ======================================================
python verify.py
if errorlevel 1 (
  echo Verification FAILED! Fix errors before pushing to GitHub.
  pause
  exit /b 1
)
git status -s
set /p msg=Enter Git commit message (e.g. Update website content): 
if "%msg%"=="" set msg=Update Vijay School Bell website
set /p confirm=Type YES to commit and push to GitHub (origin): 
if /i not "%confirm%"=="YES" (
  echo Cancelled. Nothing pushed.
  pause
  exit /b 0
)
git add .
git commit -m "%msg%"
git push -u origin HEAD
pause

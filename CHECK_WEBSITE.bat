@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Running full automated HTML, SEO, Link, Schema & Image Integrity checks...
python verify.py
if errorlevel 1 (
  echo CHECK FAILED! Review errors above or in reports\BUILD_VERIFICATION_REPORT.md
  pause
  exit /b 1
)
echo All static & SEO checks passed! Report saved in reports\BUILD_VERIFICATION_REPORT.md
pause

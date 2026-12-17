@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Regenerating SEO Keyword Mapping, Sitemaps, Robots.txt, LLMs.txt, and JSON-LD...
python scripts\generate_seo.py
if errorlevel 1 (
  echo SEO generation failed!
  pause
  exit /b 1
)
python verify.py
pause

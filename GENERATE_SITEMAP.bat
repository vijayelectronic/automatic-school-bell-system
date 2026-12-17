@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================
echo  Generate XML & HTML Sitemaps + Robots + LLMs Files
echo ======================================================
python scripts\generate_seo.py
if errorlevel 1 (
  echo Sitemap generation failed!
  pause
  exit /b 1
)
python verify.py
echo Done! Check dist\sitemap*.xml, dist\sitemap.html, dist\llms*.txt
pause

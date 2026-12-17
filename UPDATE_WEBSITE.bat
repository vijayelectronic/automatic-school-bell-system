@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ======================================================
echo  Vijay Electronics - Update Website Helper
echo ======================================================
echo 1. Update Phone / WhatsApp / Address
echo 2. Update Page SEO Title / Description
echo 3. Add a New Product Feature
echo 4. Rebuild Full Website Only
set /p choice=Choose option (1-4): 

if "%choice%"=="1" (
  set /p ph=New Mobile (Enter to keep unchanged): 
  set /p wa=New WhatsApp (Enter to keep unchanged): 
  set /p ad=New Address (Enter to keep unchanged): 
  python scripts\manage_content.py update-contact --phone "%ph%" --whatsapp "%wa%" --address "%ad%"
) else if "%choice%"=="2" (
  set /p pg=Page key (e.g. index, demo, india): 
  set /p tt=New SEO Title (Enter to skip): 
  set /p ds=New Meta Description (Enter to skip): 
  python scripts\manage_content.py update-seo --page "%pg%" --title "%tt%" --desc "%ds%"
) else if "%choice%"=="3" (
  echo Categories: zones-modes, calendar-timetable, staff-audio, hardware-control
  set /p fc=Category ID: 
  set /p fn=English Feature Name: 
  set /p fh=Hindi Feature Name: 
  set /p fd=Short Description: 
  python scripts\manage_content.py add-feature --category "%fc%" --name "%fn%" --hi "%fh%" --desc "%fd%"
) else (
  python scripts\manage_content.py rebuild
)
python verify.py
pause

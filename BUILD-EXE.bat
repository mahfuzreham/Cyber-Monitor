@echo off
title Build ResellNom Cyber Monitor V2
echo ============================================
echo   RESELLNOM CYBER MONITOR V2 - EXE BUILDER
echo ============================================
where py >nul 2>nul
if errorlevel 1 (
 echo Python 3.10+ not found. Install from https://www.python.org/downloads/windows/
 echo Enable "Add Python to PATH".
 pause
 exit /b 1
)
py -m pip install --upgrade pip
py -m pip install psutil pyinstaller
py -m PyInstaller --noconfirm --clean --windowed --onefile --name "ResellNom-Cyber-Monitor-V2" resellnom_cyber_monitor_v2.pyw
if errorlevel 1 (
 echo Build failed. Review errors above.
 pause
 exit /b 1
)
echo.
echo SUCCESS: dist\ResellNom-Cyber-Monitor-V2.exe
pause

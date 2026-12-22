@echo off
setlocal
title VOLT AUDIO - Build
python -m pip install --upgrade pyinstaller
if errorlevel 1 goto error
python -m PyInstaller --clean --noconfirm --onefile --windowed --name VOLT_AUDIO VoltAudio.py
if errorlevel 1 goto error
echo.
echo EXE generado en dist\VOLT_AUDIO.exe
pause
exit /b 0
:error
echo.
echo ERROR: No se pudo compilar. Revisá que Python este instalado y agregado al PATH.
pause
exit /b 1

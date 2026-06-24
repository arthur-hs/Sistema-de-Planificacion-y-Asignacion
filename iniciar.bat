@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel%==0 (
    python main.py
    goto :fin
)

where py >nul 2>nul
if %errorlevel%==0 (
    py main.py
    goto :fin
)

echo No se encontro Python en el PATH.
echo Instale Python 3 y marque la opcion "Add python.exe to PATH".

:fin
pause

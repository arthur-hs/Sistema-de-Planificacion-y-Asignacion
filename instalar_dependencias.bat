@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel%==0 (
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    goto :fin
)

where py >nul 2>nul
if %errorlevel%==0 (
    py -m pip install --upgrade pip
    py -m pip install -r requirements.txt
    goto :fin
)

echo No se encontro Python en el PATH.
echo En VS Code abra la terminal y ejecute:
echo python -m pip install -r requirements.txt

:fin
pause

@echo off
title GeoLab - Software de Mecánica de Suelos (Escritorio)
echo ==============================================================
echo     Iniciando GeoLab Desktop (Suelos_1.py)...
echo ==============================================================
cd /d "%~dp0"
python Suelos_1.py
if errorlevel 1 (
    echo.
    echo Ocurrio un error al ejecutar el programa.
    pause
)

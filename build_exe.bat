@echo off
rem Ejecuta esto desde la carpeta donde está Inventario.py
cd /d %~dp0

rem Instala PyInstaller y dependencias necesarias si no están presentes
python -m pip install --upgrade pip
python -m pip install pyinstaller psutil openpyxl

rem Crea el ejecutable en un único archivo de consola
python -m PyInstaller --onefile --console Inventario.py
echo.
echo Ejecutable creado en la carpeta dist\Inventario.exe
pause

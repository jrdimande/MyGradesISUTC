@echo off
setlocal

py -m pip install -r requirements-build.txt
if errorlevel 1 exit /b %errorlevel%

py -m PyInstaller --noconfirm --clean MyGradesISUTC.spec
if errorlevel 1 exit /b %errorlevel%

echo Build concluido: dist\MyGradesISUTC.exe

@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0" || exit /b 1
set PYTHONUTF8=1
py -3.12 setup_local.py
if errorlevel 1 (echo Check Python 3.12 and errors above. & pause & exit /b 1)
endlocal

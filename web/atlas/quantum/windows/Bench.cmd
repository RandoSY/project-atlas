@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv
  if errorlevel 1 goto setup
)
".venv\Scripts\python.exe" -c "import esptool,serial;assert esptool.__version__=='4.8.1'" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install esptool==4.8.1 pyserial==3.5
  if errorlevel 1 goto setup
)
".venv\Scripts\python.exe" bench.py
pause
exit /b
:setup
echo Check Python 3.12 with the py launcher and your Internet connection.
pause
exit /b 1

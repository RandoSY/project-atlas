@echo off
cd /d "%~dp0"
py -3.12 -m venv .venv || exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements-cpu.txt || exit /b 1
.venv\Scripts\python.exe cuda_test.py --backend cpu

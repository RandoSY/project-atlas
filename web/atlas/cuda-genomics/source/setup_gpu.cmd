@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run setup_cpu.cmd first. & exit /b 1)
nvidia-smi || exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements-gpu.txt || exit /b 1
.venv\Scripts\python.exe cuda_test.py --backend gpu

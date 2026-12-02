@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe genome_lab.py --backend gpu %*

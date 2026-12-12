@echo off
cd /d "%~dp0"
nvcc -O3 -std=c++14 -arch=sm_52 biomath.cu -o biomath.exe
exit /b %errorlevel%

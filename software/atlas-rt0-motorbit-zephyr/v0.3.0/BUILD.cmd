@echo off
setlocal
cd /d "%~dp0"
where west >nul 2>nul || (echo Open an nRF Connect SDK terminal first. & exit /b 1)
west build -p always -b bbc_microbit_v2 -d build --no-sysbuild . > build-log.txt 2>&1
if errorlevel 1 (type build-log.txt & exit /b 1)
type build-log.txt
if not exist build\zephyr\zephyr.hex exit /b 2
echo Review settings and copy build\zephyr\zephyr.hex to MICROBIT.

# IAS Sleep Lab 1.2 • Read, change, run

Start in this source folder. The executable contains a snapshot of the code.
Editing the .py files affects the source version. Rebuild to change the executable.
Use CPython 3.11 or 3.12 with pip and venv.

## Windows PowerShell

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe main.py cli test
    .\.venv\Scripts\python.exe main.py gui --demo

## Raspberry Pi OS

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python main.py cli test
    .venv/bin/python main.py gui --demo

On a Pi without venv install python3-venv using the OS package manager.
For the remaining commands substitute the virtual environment's Python path
above for python. Close any previous demo server before running verify.py.

    python -m unittest -v
    python verify.py
    python main.py cli --demo association 2026-09-01 2026-10-30 --x evening
    python main.py cli --demo config

## A small experiment

Look at lab.seed(). On four days the noon reading is missing. Change the
missing hour from 12 to 21 and run the temporary test again. It should fail.
The steps window ends before 20:00, so the number of eligible days goes up.
Restore 12 and repeat. This is why the test uses a freshly created database
instead of silently reusing yesterday's results.

## Build a single file directly on either target

This is an alternative native build. Use the same commands on each machine.
Python must have a shared library available. On Debian, install the matching
libpython3.x package if PyInstaller cannot find it.

    python -m pip install pyinstaller==6.22.3
    python -m PyInstaller --clean --noconfirm --onefile --console --name ias --add-data "metrics.json:." --add-data "console.tpl:." --add-data "dashboard.tpl:." --collect-all tzdata --collect-all mcp --collect-all jsonschema_specifications --collect-all certifi --collect-all google_auth_oauthlib --copy-metadata google-auth --copy-metadata pydantic --hidden-import anyio._backends._asyncio main.py

Use dist/ias.exe on Windows or dist/ias on Linux. Keep console mode so the
CLI can print and the MCP client can own stdin and stdout. Run cli test on
the result. The native rebuild recipe has not been run on either physical target.

## How the supplied preview was packaged

assemble.py documents the separate cross-packaging route used here. It expects
staging directories outside this project. It is included to explain assembly,
not needed to run the app. Windows uses the official CPython 3.12.10 x64
embedded distribution in win, Windows wheels in win/modules, and the
PyInstaller 6.22.3 console bootloader with a CArchive. bootstrap.py enters
main.py from that private extraction folder. Pi uses Debian Bookworm ARM64
python3.11-minimal, libpython3.11-minimal and libpython3.11-stdlib unpacked
in pi/root with ARM64 wheels in pi/modules. pi-launch.sh extracts them into a
temporary directory. Raspberry Pi OS supplies shared libraries including
OpenSSL 3, SQLite, libffi8, libbz2, liblzma, zlib and libexpat. Use an
executable temporary filesystem with at least 150 MB free. Each process
extracts its own copy. A forced termination can leave temporary files.

Both packages include the application sources and dependency license files.
The official runtimes and build tools are available from python.org,
packages.debian.org and pypi.org. requirements.txt identifies the application
dependencies. The source test suite uses mock responses for OAuth and HTTP.

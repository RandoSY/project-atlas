# v0.2.0-r1 validation — December 22, 2026

Distribution revision: **0.2.0-r1**. Firmware / protocol: **0.2.0**. Source baseline: reviewed commit `96657c1e9026e0ba6408e13d0b145dc99e7d482a`.

## Independently executed on the Linux release host

| Test | Result |
|---|---|
| Manifest/header consistency (`python tools/make_profile.py --check`) | PASS |
| Native C++ model (`g++ -std=c++11 -Wall -Wextra -Werror -Iinclude test/native/test_model.cpp`) | PASS |
| JavaScript payload/GATT comparator (`node test/native/test_web_protocol.js`) | PASS |
| JS syntax (`node --check web/app.js`; `node --check web/bench.js`) | PASS |
| Independent Python probe regressions (`python test/native/test_probe.py`) | 2/2 PASS |
| New release/manifest regressions (`python test/native/test_release.py`) | 5/5 PASS |
| Pi collector suite (`cd pi && python -m unittest discover -s tests -v`) | 10/10 PASS |
| CLI simulation and report identity | Included in release regressions; PASS, synthetic only |

Compared exact Git blob hashes of the reviewed `platformio.ini`, `src/main.cpp`, `include/config.hpp`, `include/ias_model.hpp`, `include/gatt_profile.hpp`, and `gatt_profile.json`: all unchanged. Thus the reviewed distinct-name firmware identity is still `IAS-EMU-01|0.2.0|`, not `0.2.0-r1`.

## Prior evidence, not new r1 tests

- Reviewed Windows three-target PlatformIO link results, 10/10 Windows collector unit tests, COM5 CH340 programming and status PASS, partial BLE telemetry before the reviewed reflash: see BUILD_VALIDATION.md and docs/bench-record-2026-12-22.md.
- Original v0.2.0 browser demo 18/18 and mocked-browser checks: historical baseline examples under docs/. Generate fresh r1 reports locally.
- No new physical firmware build/flash was performed on this release host (PlatformIO unavailable); no physical Pi, watch or long-run test. Local headless browser executable was unavailable; browser protocol and syntax checks passed, and browser test now asserts both revision fields.

## Remaining reliability work

SQLite NORMAL + commits on telemetry/status/report/shutdown reduces synchronous commits, but occasional storage stalls remain possible on the BLE event loop. Abrupt loss of power can lose recent observations. Investigate actual 1 GB Pi memory, gaps, coexistence, shutdown and recovery. Validate independently against genuine PineTime and keep real and synthetic records separate. This is not clinical or production acceptance.

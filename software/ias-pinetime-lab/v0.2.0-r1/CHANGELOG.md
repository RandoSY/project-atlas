# Changelog — IAS PineTime BLE Laboratory

All notable changes to this repository are recorded here with the files affected, rationale, and verification evidence.

**Baseline reference:** Original archive `IAS-PineTime-Emulator-v0.2.0.zip` (December 22, 2026), retained in the historical v0.2.0 directory.

---

## v0.2.0-r1 — 2026-12-22 (current maintenance distribution)

- Package reviewed source commit `96657c1e9026e0ba6408e13d0b145dc99e7d482a` as a separate release. Keep the original archive and firmware identity unchanged.
- Explicit distribution version in Chrome UI, HTML/JSON reports, CLI reports and version commands; protocol remains 0.2.0.
- Reject whitespace and other non-hex characters in manifest initial_hex, including input over the 64-byte buffer. Add regression checks.
- Preserve prior Windows build and partial hardware evidence; actual Pi endurance, complete dual-link test and genuine watch qualification remain pending.

## v0.2.0 — 2026-12-22 (Windows bring-up & code review fixes)

> Note: Firmware and protocol version remain **`0.2.0`** to stay compatible with the v0.2.0 Chrome console, the Pi collector `IAS-EMU-01|0.2.0|` identity check, and the published User's & Programmer's Guide.

### Raspberry Pi 5 Collector
- **`pi/ias_pinetime.py`**
  - Set SQLite `PRAGMA synchronous=NORMAL` (safe from corruption in WAL mode) and added `Recorder.flush()` commit batching (commits immediately on `status`, every `2.0` s on telemetry events, before `report()`, and on `close()`) instead of issuing a synchronous `fsync` commit on every notification.
  - Added `Recorder.mark_connected()` and called it right before emitting `"connected"` in both `ble_session()` and `sim_session()`, preventing slow BLE scan/discovery (>3 s) from immediately reporting channels as `'stale'` instead of `'waiting'`.
  - Fixed duplicate initial `"connected"` status rows by initializing `next_status` to `time.monotonic() + args.status_seconds` in `ble_session()` and `args.status_seconds` in `sim_session()`.
  - Returned explicit completion boolean from `run_collect()` instead of re-deriving completion via wall/monotonic elapsed time in `main()`.
  - Wrapped `inspect_db()`'s read-only SQLite connection in `contextlib.closing(...)` so file handles are released promptly.
  - Used `.decode(errors='replace')` when reading the BLE `2a25` serial identity string.

### Firmware (ESP32-C3)
- **`include/ias_model.hpp`**
  - Added `Action::Save` and `Action::Forget` to `ias::Action` and handled `save`/`forget` inside `ias::command()` so leading/trailing whitespace and extra-argument rejection match every other command.
- **`src/main.cpp`**
  - Defined `#define IAS_VERSION "0.2.0"` once and reused it for both `VERSION` and the BLE `2a25` `serial_identity` value (`"IAS-EMU-01|" IAS_VERSION "|..."`).
  - Updated `nybble()` to decode uppercase `'A'..'F'` hex digits in addition to lowercase `'a'..'f'`.
  - Moved `save`/`forget` execution into `switch(r.action)` in `execute()`, preserving exact `"OK"`, `"ERR settings unavailable"`, and `"ERR storage operation failed"` responses with early `return` so `"OK"` is never printed twice.

### Tooling & Web Console
- **`tools/make_profile.py`**
  - Specified `encoding='utf-8'` when reading `gatt_profile.json` and `include/gatt_profile.hpp`.
  - Normalized `initial_hex` to lowercase and validated even length, `<= 128` hex characters (64-byte firmware buffer cap), and valid hex content via `bytes.fromhex(...)`.
- **`tools/ble_probe.py`**
  - Specified `encoding='utf-8'` when reading `gatt_profile.json`.
  - Normalized observed service UUID keys with `normalize(x['uuid'])` in `compare()`.
- **`web/app.js`**
  - Cleared `bleBuild = null` inside `disconnected()` so disconnected exports cannot retain a prior device's build string.

### Tests & Repository Hygiene
- **`pi/tests/test_collector.py`**
  - Wrapped SQLite connections in `contextlib.closing(...)` in `test_freshness_invalid_and_throttle` and `test_simulated_drop_and_recovery` (fixes Windows `PermissionError` / `WinError 32` during `TemporaryDirectory` cleanup).
  - Added `test_mark_connected_prevents_premature_stale` and `test_sim_session_no_duplicate_initial_connected_status`, and asserted `run_collect()` returns `True` on completed duration runs.
- **`test/native/test_model.cpp`**
  - Added assertions for `save`, `  save  `, `forget`, `  forget `, and rejection of `save extra`.
- **`.gitignore`**
  - Added `00/` to ignore the local baseline archive directory.
  - Added `!docs/platformio-build.log` so the verification build log remains tracked while other `*.log` files stay ignored.
- **Documentation added/refreshed**
  - Added `CHANGELOG.md` and `docs/bench-record-2026-12-22.md`.
  - Added high-contrast README banner logo `docs/ias-pinetime-lab-logo.png` (`1344 × 756` PNG) and embedded it at the top of `README.md`.
  - Refreshed `BUILD_VALIDATION.md` and `docs/platformio-build.log` from sequential three-target PlatformIO build and Windows native verification runs.
  - Initialized a local Git repository with commit 1 matching the untouched `00/IAS-PineTime-Emulator-v0.2.0.zip` baseline and commit 2 containing all fixes and documentation.

---

## v0.2.0 — 2026-12-22 (Initial baseline import)

- Imported unmodified release package from `00/IAS-PineTime-Emulator-v0.2.0.zip`.
- See `README.md`, `BENCH_TEST.md`, and the original Linux baseline section of `BUILD_VALIDATION.md` for full scope and validation notes.

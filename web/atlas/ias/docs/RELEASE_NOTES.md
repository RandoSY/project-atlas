# IAS PineTime BLE Laboratory: v0.2.0-r1 (CURRENT)

**Distribution:** `0.2.0-r1`  
**Firmware / BLE protocol:** `0.2.0` (unchanged)  
**GATT reference:** InfiniTime 1.16.1  
**Reviewed source:** [96657c1e](https://github.com/RandoSY/project-atlas/commit/96657c1e9026e0ba6408e13d0b145dc99e7d482a)

## What changed
- Carry forward the Antigravity/Google NEON review corrections: SQLite WAL NORMAL and batched commits; reliable startup freshness and duration-completion semantics; Windows SQLite handles; consistent serial save/forget parsing; uppercase hex; UTF-8 tools; UUID normalization; removal of stale BLE build identity.
- Close the remaining manifest hex whitespace loophole, with regressions.
- Add explicit distribution version to Chrome, HTML/JSON bench reports and CLI reports; existing protocol/version fields remain compatible. `--version` works for the Pi collector and independent probe.
- Update README, bench procedure and guide. Historical baseline reports remain clearly identified. Portable bench record omits the physical board addresses.

## Upgrade
1. Extract `IAS-PineTime-Emulator-v0.2.0-r1.zip` into a new folder; do not overwrite the previous installation.
2. Open Start-IAS-Console.cmd, confirm distribution v0.2.0-r1 and firmware protocol 0.2.0 in Chrome.
3. For a board already flashed with the reviewed 0.2.0 firmware, no reflash is necessary solely to change the distribution label. If you have the older original firmware, rebuild/upload the r1 source with the correct PlatformIO environment (CH340 uses esp32c3_uart).
4. Copy the new isolated pi/ collector into a separate lab directory and use new SQLite and JSON output paths. Do not start a production IAS service or merge synthetic telemetry.
5. Start with the demo and short hardware tests; follow BENCH_TEST.md before endurance.

## Evidence and limits
Windows three-target build, 10 software collector tests, physical C3 USB programming/status PASS and limited BLE telemetry on the pre-reflash build were reported before this packaging. See BUILD_VALIDATION.md and docs/bench-record-2026-12-22.md. Firmware and GATT files are unchanged from that reviewed source. The r1 tests in R1_VALIDATION.md are host-side checks. SQLite commits are reduced, not eliminated from the BLE event loop. Abrupt power loss may lose recent data. Physical post-reflash dual-link, Pi memory/endurance, genuine PineTime interoperability and clinical validity remain unverified.

[Latest IAS subproject release](https://github.com/RandoSY/project-atlas/tree/main/software/ias-pinetime-lab) | [ATLAS exhibit](https://randosy.github.io/project-atlas/atlas/ias/)

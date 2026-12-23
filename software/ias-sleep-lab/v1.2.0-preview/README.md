# IAS Sleep Lab · 1.2.0-preview

**One program, three interfaces (`gui`, `cli`, `mcp`) over one shared SQLite + Spearman analysis engine (`source/lab.py`).**

Extends the Project ATLAS *Beyond Step Count* inquiry from synthetic PineTime BLE telemetry (`v0.2.0-r1`) and the initial Google Health Importer (`1.0.0-preview`) to a full local-first sleep & activity laboratory with a read-only Model Context Protocol (MCP) server for AI-assisted exploratory analysis.

## Quick Start

1. Download and extract [`IAS-Sleep-Lab-1.2.0-preview.zip`](IAS-Sleep-Lab-1.2.0-preview.zip) (contains `Windows/ias.exe`, `Pi/ias`, `source/`, `START-HERE.html`, `LIVE-CHECK.txt`, `TESTED.txt`, and `SHA256SUMS.txt`).
2. Verify offline parity across all three interfaces (no Google account required):
   - Windows PowerShell: `.\Windows\ias.exe cli test`
   - Raspberry Pi OS (64-bit): `chmod +x ./Pi/ias && ./Pi/ias cli test`
   - Expected output: `PASS | GUI handler = CLI = MCP tool | 56 pairs | rho -0.876`
3. Open `START-HERE.html` for the full 5-lesson interactive guide, or launch the synthetic 60-day demo (`gui --demo`).
4. For live Google Health API v4 ingestion, place your own **Desktop app** OAuth JSON at `%USERPROFILE%\IAS-Health\client.json` (Windows) or `~/IAS-Health/client.json` (Linux/Pi) and follow `LIVE-CHECK.txt`.

## Documentation & Case Study

- **[Programmer's & User's Guide (PDF, 16 pp.)](docs/IAS-Sleep-Lab-1.2.0-Programmers-and-Users-Guide.pdf)** — OAuth 2.0 + PKCE theory, Google Health API v4 fetching, SQLite schema, security boundaries, honest statistical audit, and MCP integration.
- **[De-Identified 366-Day N=1 Case Study (PDF, 4 pp.)](docs/IAS-Sleep-Lab-1.2.0-Deidentified-N1-Case-Study.pdf)** — Empirical test of *Beyond Step Count* showing why raw daytime steps (`rho = -0.007`) failed to explain wakefulness while timing, time-in-bed bloat, and a Half 1 → Half 2 structural shift (`83.5% -> 72.4%` efficiency, `p = 6.0e-9`) dominated. All calendar dates and personal identifiers are removed.
- **[Live ATLAS Exhibit](https://randosy.github.io/project-atlas/atlas/ias/sleep-lab/)** — Interactive overview and figures.

## Changes Highlighted in This Maintenance Build (Dec 23, 2026)

- **Chrome-only browser launcher** (`find_chrome()` / `ias-chrome`) in `source/ias.py` and `source/desktop.py` (repacked into `Windows/ias.exe` preserving the original CPython 3.12.10 runtime and bootloader).
- **Clearer Google OAuth / API diagnostics** (`api_error()` in `ias.py` and `explorer.py`, explicit `"web"` vs `"installed"` client rejection, clean expired-token messaging).
- **Live acceptance verified on Windows 11 x64:** OAuth 2.0 + PKCE login, Google Health API v4 hourly + sleep/exercise import, local SQLite storage, and read-only MCP stdio tool exchange (`daily_summary`, `hourly_activity`, `sleep_association`).

## Privacy & Research Boundary

Keep `client.json`, `token.json`, `*.sqlite3`, and private journal notes strictly on your own computer. MCP mode opens SQLite read-only (`?mode=ro` + `PRAGMA query_only=ON`), strips free-text notes, and never reads credentials or calls Google APIs. This software and case study are for open scientific inquiry and software verification — **not a medical device or diagnosis**.

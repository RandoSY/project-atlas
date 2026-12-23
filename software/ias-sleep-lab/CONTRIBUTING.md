# Contributing to IAS Sleep Lab

Thank you for your interest in contributing to **IAS Sleep Lab**, part of [Project ATLAS](https://randosy.github.io/project-atlas/atlas/).

## Scope & Design Principles

Contributions should preserve the laboratory's core methodological invariants:

1. **Local-first privacy:** OAuth credentials (`client.json`, `token.json`), real SQLite archives (`ias.sqlite3`), and free-text journal notes must never enter version control, test fixtures, or MCP outputs.
2. **Honest missing data (`NULL ≠ 0`):** Unknown or unobserved hours remain `NULL`/`None` and must never be coerced to zero.
3. **Provenance separation:** Keep wearable-only streams (`google-wearables`) explicitly distinguishable from `all-sources` aggregates.
4. **Read-only MCP enforcement:** Any MCP tool must enforce SQLite read-only access (`?mode=ro` URI + `PRAGMA query_only=ON`) rather than relying solely on tool annotations.
5. **Dual licensing:** Code contributions are licensed under the **MIT License** (`LICENSE`). Documentation, figures, and manuscript text are licensed under **CC-BY-4.0** (`LICENSE-DOCS`).

## Setting Up & Running Tests

From `software/ias-sleep-lab/v1.2.0-preview/source/`:

```bash
python -m pip install -r requirements.txt
python test_ias.py
python test_lab.py
python verify.py
```

All tests run completely offline against deterministic synthetic fixtures (`seed=815`) and require no Google Cloud credentials.

## Reporting Bugs & Requesting Features

Open an issue at <https://github.com/RandoSY/project-atlas/issues> with the prefix `[IAS Sleep Lab]` and include:

- Operating system and architecture (Windows x64, Raspberry Pi OS arm64, Linux, macOS)
- Interface used (`gui`, `cli`, or `mcp`)
- Whether the issue occurred in **synthetic demo mode** or **live Google Health API mode**
- Sanitized error message or traceback (never paste tokens, `client.json`, or personal sleep records)

## Pull Request Checklist

- [ ] Code changes are minimal, readable, and accompanied by unit tests where applicable.
- [ ] `test_ias.py` and `test_lab.py` pass locally with zero failures.
- [ ] No credentials, personal paths, calendar dates, or real health records are included in diffs.
- [ ] Changes adhere to the [Code of Conduct](CODE_OF_CONDUCT.md).

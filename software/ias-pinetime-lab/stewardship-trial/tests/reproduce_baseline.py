#!/usr/bin/env python3
"""IAS stewardship candidate: read-only v0.2.0-r1 host reproduction.

Invoke with a directory containing the exact released files and release ZIP:
    python3 reproduce_baseline.py /path/to/v0.2.0-r1
Optionally supply --chrome /path/to/working/chromium for synthetic browser tests.
No hardware, network downloads, dependency installation or production database.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

ARCHIVE = "IAS-PineTime-Emulator-v0.2.0-r1.zip"
ARCHIVE_SHA256 = "3909df88d0503e139ef942813d540aed5ae003a1b1d073c859061e5a1d777384"
PREFIX = "IAS-PineTime-Emulator-v0.2.0-r1/"
MANIFEST = "SHA256SUMS.txt"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check_release(root: Path) -> None:
    """Anchor the tree to the declared archival SHA, not merely its own manifest."""
    archive = root / ARCHIVE
    if digest(archive.read_bytes()) != ARCHIVE_SHA256:
        raise ValueError("archive SHA-256 mismatch")
    print("PASS archive SHA-256:", ARCHIVE_SHA256, flush=True)
    manifest_bytes = (root / MANIFEST).read_bytes()
    expected = {}
    for line in manifest_bytes.decode("utf-8").splitlines():
        sha, name = line.split(maxsplit=1)
        if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
            raise ValueError("invalid manifest digest")
        if (PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts
                or "\\" in name or name in expected):
            raise ValueError("unsafe or duplicate manifest path")
        expected[name] = sha
    if len(expected) != 40:
        raise ValueError("unexpected manifest count")
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        wanted = {PREFIX + name for name in expected} | {PREFIX + MANIFEST}
        if len(names) != len(wanted) or set(names) != wanted:
            raise ValueError("archive member inventory mismatch")
        if z.testzip() is not None:
            raise ValueError("archive CRC check failed")
        if z.read(PREFIX + MANIFEST) != manifest_bytes:
            raise ValueError("manifest differs from archived copy")
        for name, sha in expected.items():
            path = root / name
            if not path.resolve().is_relative_to(root):
                raise ValueError("manifest path resolves outside baseline")
            if digest(path.read_bytes()) != sha or digest(z.read(PREFIX + name)) != sha:
                raise ValueError(f"checksum mismatch: {name}")
    print(f"PASS {len(expected)}/40 tree and archive member SHA-256; 41/41 ZIP entries, CRC and manifest match", flush=True)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("baseline", type=Path)
    p.add_argument("--chrome", type=Path, help="explicit working Chromium executable for synthetic tests")
    args = p.parse_args()
    root = args.baseline.resolve()
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.pop("IAS_EXAMPLES", None)  # do not regenerate packaged evidence
    env.pop("IAS_TEST_CHROME", None)
    results: list[tuple[str, str, float]] = []

    def run(name: str, cmd: list[str], cwd: Path = root, seconds: int = 60) -> bool:
        start = time.monotonic()
        print(f"\n== {name}: {cmd!r} ==", flush=True)
        if not shutil.which(cmd[0]):
            print("SKIP: executable unavailable")
            results.append((name, "SKIP", 0.0))
            return False
        try:
            cp = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True,
                                text=True, errors="replace", timeout=seconds)
            print(cp.stdout, end="")
            print(cp.stderr, end="")
            state = "PASS" if cp.returncode == 0 else "FAIL"
            print(f"{state}: exit={cp.returncode}", flush=True)
        except (OSError, subprocess.TimeoutExpired) as exc:
            state = "FAIL"
            print(f"FAIL: {exc}", flush=True)
        results.append((name, state, time.monotonic() - start))
        return state == "PASS"

    print("Python", sys.version.split()[0], flush=True)
    try:
        check_release(root)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"FAIL integrity gate: {exc}")
        return 1

    with tempfile.TemporaryDirectory(prefix="ias-baseline-") as t:
        exe = str(Path(t) / ("test_model.exe" if os.name == "nt" else "test_model"))
        run("manifest generator", [sys.executable, "tools/make_profile.py", "--check"])
        compiled = run("C++ model compile", ["g++", "-std=c++11", "-Wall", "-Wextra", "-Werror",
                                            "-Iinclude", "test/native/test_model.cpp", "-o", exe])
        if compiled:
            run("C++ model", [exe])
        else:
            results.append(("C++ model", "SKIP", 0.0))
        run("JS protocol", ["node", "test/native/test_web_protocol.js"])
        run("JS app syntax", ["node", "--check", "web/app.js"])
        run("JS bench syntax", ["node", "--check", "web/bench.js"])
        run("mock Python probe", [sys.executable, "test/native/test_probe.py", "-v"])
        run("release regressions", [sys.executable, "test/native/test_release.py", "-v"])
        run("Pi collector synthetic/mocked", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
            cwd=root / "pi")
        if args.chrome is not None and args.chrome.is_file() and importlib.util.find_spec("playwright"):
            env["IAS_TEST_CHROME"] = str(args.chrome.resolve())
            run("browser synthetic DEMO", [sys.executable, "test/browser/demo_check.py"], seconds=120)
            run("browser mock BLE/USB", [sys.executable, "test/browser/mock_check.py"], seconds=60)
        else:
            print("SKIP: browser tests require explicit working Chromium and Playwright")
            results.extend([("browser synthetic DEMO", "SKIP", 0.0), ("browser mock BLE/USB", "SKIP", 0.0)])

    print("\n== Verify immutable baseline after checks ==", flush=True)
    try:
        check_release(root)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"FAIL post-test integrity gate: {exc}")
        return 1

    print("\n== Command-level summary (integrity gates separate) ==")
    for name, state, elapsed in results:
        print(f"{state:4} {name} ({elapsed:.2f}s)")
    counts = {state: sum(r[1] == state for r in results) for state in ("PASS", "FAIL", "SKIP")}
    print(" ".join(f"{state}={n}" for state, n in counts.items()))
    print("No physical BLE, hardware firmware build/flash, clinical or endurance acceptance.")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

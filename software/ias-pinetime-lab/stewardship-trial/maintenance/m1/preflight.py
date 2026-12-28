#!/usr/bin/env python3
"""Read-only, fail-closed M1 gate for an isolated native Linux candidate checkout.

No build, install, network request, service operation, mail or production access.
Version commands run outside the source directory to avoid source-local
toolchain overrides. Exit 0 = prerequisites match; 2 = blocked, not build failure.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

PINS = (
    "source_revision", "cargo_toml_sha256", "cargo_lock_sha256",
    "os_id", "os_version_id", "machine", "rust_host", "rustc_version",
    "cargo_version", "cc_version", "pkg_config_version", "dbus_pkgconfig_version",
)


def probe(argv, cwd):
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                           timeout=10, check=False)
        return {"exit": p.returncode, "stdout": p.stdout.strip(),
                "stderr": p.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"exit": None, "stdout": "", "stderr": type(exc).__name__}


def value(result):
    return result["stdout"] if result["exit"] == 0 else None


def observe_environment(packages, toolchain_bin=None):
    # A neutral temporary cwd prevents source-local rustup overrides. No build
    # commands are run even when every check passes.
    with tempfile.TemporaryDirectory() as cwd:
        commands = {
            "rustc_version": ["rustc", "--version"],
            "rust_details": ["rustc", "-vV"],
            "cargo_version": ["cargo", "--version"],
            "cc_version": ["cc", "--version"],
            "pkg_config_version": ["pkg-config", "--version"],
            "dbus_pkgconfig_version": ["pkg-config", "--modversion", "dbus-1"],
        }
        results = {}
        for k, argv in commands.items():
            if argv[0] in ("rustc", "cargo"):
                binary = (str(toolchain_bin.resolve() / argv[0]) if toolchain_bin
                          else shutil.which(argv[0]))
                rustup = shutil.which("rustup")
                # Reject rustup shims, including hardlinks, to avoid implicit
                # toolchain installation. Supply the installed toolchain's bin.
                if binary and rustup and Path(binary).exists() and os.path.samefile(binary, rustup):
                    results[k] = {"exit": None, "stdout": "",
                                  "stderr": "rustup shim refused; specify installed --toolchain-bin"}
                    continue
                if binary:
                    argv = [binary, *argv[1:]]
            results[k] = probe(argv, cwd)
        native = {p: probe(["dpkg-query", "-W", "-f=${Version}", "--", p], cwd)
                  for p in packages}
    o = {k: value(v) for k, v in results.items() if k != "rust_details"}
    if o["cc_version"]:
        o["cc_version"] = o["cc_version"].splitlines()[0]
    details = value(results["rust_details"]) or ""
    o["rust_host"] = next((l[6:] for l in details.splitlines()
                           if l.startswith("host: ")), None)
    try:
        os_info = platform.freedesktop_os_release()
    except OSError:
        os_info = {}
    o.update(os_id=os_info.get("ID"), os_version_id=os_info.get("VERSION_ID"),
             machine=platform.machine(), native_packages={p: value(r) for p, r in native.items()},
             probes={**results, "native_packages": native})
    return o


def observe_source(source):
    if source is None:
        return {"source_available": False}
    source = source.resolve()
    root = probe(["git", "rev-parse", "--show-toplevel"], source)
    if value(root) != str(source):
        return {"source_available": False, "source_error": "Not a standalone Git checkout root"}
    revision = probe(["git", "rev-parse", "HEAD"], source)
    status = probe(["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "status", "--porcelain",
                    "--untracked-files=all"], source)
    facts = {"source_available": True, "source_revision": value(revision),
             "source_clean": status["exit"] == 0 and not status["stdout"]}
    for file, key in (("Cargo.toml", "cargo_toml_sha256"), ("Cargo.lock", "cargo_lock_sha256")):
        p = source / file
        # Do not read through symlinks outside the checkout.
        tracked = probe(["git", "ls-files", "--error-unmatch", "--", file], source)
        facts[key] = (hashlib.sha256(p.read_bytes()).hexdigest()
                      if p.is_file() and not p.is_symlink() and tracked["exit"] == 0 else None)
    return facts


def evaluate(m, o):
    issues = []
    if m.get("schema") != 1:
        issues.append("Unsupported manifest schema; use schema 1.")
    if not o.get("source_available"):
        issues.append("Supply an authorized sanitized standalone candidate checkout; no production access.")
    elif not o.get("source_clean"):
        issues.append("Candidate checkout is dirty or status unavailable; use a clean checkout.")
    for key in PINS:
        expected = m.get(key)
        actual = o.get(key)
        if not isinstance(expected, str) or not expected.strip():
            issues.append(f"{key}: missing verified pin; capture it from the candidate, not history.")
        elif key == "source_revision" and not re.fullmatch("[0-9a-f]{40}", expected):
            issues.append("source_revision: expected full 40-hex Git commit.")
        elif key.endswith("_sha256") and not re.fullmatch("[0-9a-f]{64}", expected):
            issues.append(f"{key}: expected a 64-hex SHA-256.")
        elif actual != expected:
            issues.append(f"{key}: expected {expected!r}, observed {actual!r}; restore the pinned prerequisite.")
        if actual is None and key in ("rustc_version", "cargo_version", "dbus_pkgconfig_version", "pkg_config_version", "cc_version"):
            issues.append(f"{key}: unavailable; prepare the isolated toolchain/dependency before compiling.")
    packages = m.get("native_packages")
    if not isinstance(packages, dict) or not {"libdbus-1-dev", "pkg-config"} <= packages.keys():
        issues.append("native_packages: pin libdbus-1-dev and pkg-config (or document an adapted manifest/gate).")
    else:
        for name, expected in sorted(packages.items()):
            actual = o.get("native_packages", {}).get(name)
            if not isinstance(expected, str) or not expected.strip():
                issues.append(f"{name}: missing verified package version.")
            elif actual != expected:
                issues.append(f"{name}: expected package {expected!r}, observed {actual!r}.")
    if m.get("jobs") != 1:
        issues.append("jobs: require one worker for this trial plan.")
    if type(m.get("default_features")) is not bool:
        issues.append("default_features: explicitly record true or false.")
    features = m.get("features")
    if not isinstance(features, list) or any(not isinstance(f, str) or not f.strip() for f in features):
        issues.append("features: record the exact enabled feature list (possibly []).")
    selection = m.get("test_selection")
    if not isinstance(selection, list) or not selection or any(not isinstance(t, str) or not t.strip() for t in selection):
        issues.append("test_selection: document named tests/checks before a clean build.")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("manifest.json"))
    parser.add_argument("--source", type=Path, help="disposable standalone candidate Git checkout only")
    parser.add_argument("--toolchain-bin", type=Path, help="already installed direct rustc/cargo binaries; no rustup shell shims")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text())
        if not isinstance(manifest, dict):
            raise ValueError("manifest must be a JSON object")
        packages = manifest.get("native_packages")
        packages = sorted(packages) if isinstance(packages, dict) else []
        observed = observe_environment(packages, args.toolchain_bin)
        observed.update(observe_source(args.source))
        issues = evaluate(manifest, observed)
    except (OSError, ValueError) as exc:
        print(json.dumps({"result": "BLOCKED", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps({"result": "BLOCKED" if issues else "PREFLIGHT PASS",
                      "observed": observed, "issues": issues,
                      "build_invoked": False}, indent=2))
    return 2 if issues else 0


if __name__ == "__main__":
    sys.exit(main())

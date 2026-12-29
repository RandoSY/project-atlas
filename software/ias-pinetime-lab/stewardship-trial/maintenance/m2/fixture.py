#!/usr/bin/env python3
"""M2 disposable maintenance model. No actual services, Rust build or mail.
Only accepts newly created, marked /tmp/ias-m2-* fixture roots.
"""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import uuid

MARKER = b"IAS M2 SYNTHETIC FIXTURE ONLY\n"
LEDGER = b"synthetic-day,1,fixed-ledger-row\n"
NAMES = ("source.json", "program.bin", "template.html", "config.json")
VERSIONS = ("baseline", "candidate")


class FixtureError(Exception):
    pass


def dump(obj):
    return json.dumps(obj, sort_keys=True).encode() + b"\n"


def digest(b):
    return hashlib.sha256(b).hexdigest()


def token(prefix):
    return prefix + "-" + uuid.uuid4().hex


def root_path(raw):
    p = Path(raw)
    # Reject aliases, relative paths and roots outside the disposable area.
    if not p.is_absolute() or p.parent != Path(tempfile.gettempdir()).resolve():
        raise FixtureError("Use a direct absolute temporary-directory child.")
    if not re.fullmatch(r"ias-m2-[a-zA-Z0-9_-]+", p.name) or p.is_symlink():
        raise FixtureError("Use an ias-m2-* disposable root, not an existing installation.")
    return p


def guard(root):
    if not root.is_dir() or not (root / ".fixture").is_file():
        raise FixtureError("Fixture marker missing; init a new fixture first.")
    # No reading/writing through symlinks anywhere in the fixture.
    if any(p.is_symlink() for p in root.rglob("*")):
        raise FixtureError("Fixture contains a symlink; refusing.")
    if (root / ".fixture").read_bytes() != MARKER:
        raise FixtureError("Fixture marker mismatch.")
    if (root / "ledger.txt").read_bytes() != LEDGER:
        raise FixtureError("Synthetic ledger mismatch; refusing.")
    for directory in ("generations", "backups", "captures"):
        if not (root / directory).is_dir():
            raise FixtureError("Fixture structure missing: " + directory)


@contextmanager
def locked(root):
    guard(root)
    with (root / ".lock").open("rb") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        guard(root)
        yield


def write_atomic(p, data):
    tmp = p.parent / token(".tmp")
    with tmp.open("xb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())
    os.replace(tmp, p)


def files_for(version):
    if version not in VERSIONS:
        raise FixtureError("Unknown synthetic version.")
    source = dump({"version": version, "sample_count": 3})
    return {
        "source.json": source,
        # Deterministic mock build artifact, intentionally not a real executable.
        "program.bin": b"MOCK-BINARY:" + digest(source).encode() + b"\n",
        "template.html": b"<p>TEST ONLY | @version@ | @status@ | @warning@</p>\n",
        "config.json": dump({"delivery": "offline_capture_only", "test": True}),
    }


def manifest(directory):
    if set(p.name for p in directory.iterdir()) != set(NAMES):
        raise FixtureError("Unexpected staged/snapshot file set.")
    return {name: digest((directory / name).read_bytes()) for name in NAMES}


def stage(root, version, fault=None):
    d = root / "generations" / token("gen")
    d.mkdir()
    expected = files_for(version)
    (d / "source.json").write_bytes(expected["source.json"])
    if fault == "build":
        raise FixtureError("Injected mock build failure before switch.")
    for name in NAMES[1:]:
        (d / name).write_bytes(expected[name])
    mock_service(d, "stage-check")
    return d


def mock_service(directory, nonce):
    source = json.loads((directory / "source.json").read_bytes())
    version = source.get("version")
    expected = files_for(version)
    if manifest(directory) != {n: digest(b) for n, b in expected.items()}:
        raise FixtureError("Mock service integrity check failed.")
    # No real service, database, personal data, mail or network.
    status = "healthy"
    warning = "SYNTHETIC DATA — NOT A REAL IAS REPORT"
    return {"version": version, "status": status, "warning": warning,
            "test": True, "delivery": "offline_capture_only", "nonce": nonce,
            "html": expected["template.html"].decode().replace("@version@", version)
                    .replace("@status@", status).replace("@warning@", warning)}


def active(root):
    name = (root / "active.txt").read_text().strip()
    if not re.fullmatch(r"gen-[0-9a-f]{32}", name):
        raise FixtureError("Invalid active generation pointer.")
    d = root / "generations" / name
    if not d.is_dir():
        raise FixtureError("Missing active generation.")
    return d


def switch(root, d):
    if d.parent != root / "generations":
        raise FixtureError("Invalid generation.")
    write_atomic(root / "active.txt", (d.name + "\n").encode())


def fresh_capture(root):
    nonce = token("capture")
    report = mock_service(active(root), nonce)
    if report["status"] != "healthy" or not report["test"] or report["delivery"] != "offline_capture_only":
        raise FixtureError("Mock report check failed.")
    p = root / "captures" / (nonce + ".json")
    write_atomic(p, dump(report))
    # Read the stored capture, not just an in-memory report.
    if json.loads(p.read_bytes()) != report:
        raise FixtureError("Capture readback mismatch.")
    return report


def backup(root, d):
    b = root / "backups" / token("backup")
    b.mkdir()
    shutil.copytree(d, b / "files")
    expected = manifest(d)
    if manifest(b / "files") != expected:
        raise FixtureError("Backup verification failed.")
    write_atomic(b / "manifest.json", dump(expected))
    return b.name


def restore(root, name, fault=None):
    if not re.fullmatch(r"backup-[0-9a-f]{32}", name):
        raise FixtureError("Invalid backup ID.")
    b = root / "backups" / name
    expected = json.loads((b / "manifest.json").read_bytes())
    if manifest(b / "files") != expected:
        raise FixtureError("Backup digest mismatch; refusing restore.")
    if fault == "rollback":
        raise FixtureError("Injected rollback failure before restore switch.")
    d = root / "generations" / token("gen")
    shutil.copytree(b / "files", d)
    if manifest(d) != expected:
        raise FixtureError("Restored files do not match backup.")
    mock_service(d, "restore-stage-check")
    switch(root, d)
    report = fresh_capture(root)
    if manifest(active(root)) != expected:
        raise FixtureError("Restored active digests differ.")
    guard(root)
    return report


def init(root):
    root.mkdir()  # must not exist
    (root / ".fixture").write_bytes(MARKER)
    (root / ".lock").write_bytes(b"")
    (root / "ledger.txt").write_bytes(LEDGER)
    for name in ("generations", "backups", "captures"):
        (root / name).mkdir()
    switch(root, stage(root, "baseline"))
    return {"result": "INITIALIZED", "report": fresh_capture(root)}


def install(root, version, fault):
    old = active(root)
    old_report = mock_service(old, "preflight")
    before = manifest(old)
    # Repeat normal install is a verified no-op with a fresh capture.
    if fault is None and old_report["version"] == version:
        report = fresh_capture(root)
        guard(root)
        return 0, {"result": "NO_CHANGE", "report": report, "before": before,
                   "after": manifest(active(root))}
    try:
        candidate = stage(root, version, fault)
        b = backup(root, old)
    except (FixtureError, OSError, ValueError) as exc:
        guard(root)
        if active(root) != old or manifest(active(root)) != before:
            raise FixtureError("Pre-switch failure modified active files.") from exc
        return 3, {"result": "STAGE_FAILED_ACTIVE_UNCHANGED", "error": str(exc),
                   "before": before, "after": manifest(active(root)),
                   "report": mock_service(active(root), "stage-failure-check")}
    switch(root, candidate)
    attempted = None
    try:
        report = fresh_capture(root)
        attempted = report
        if fault in ("postcheck", "rollback"):
            raise FixtureError("Injected post-switch report verification rejection.")
        if report["version"] != version:
            raise FixtureError("Fresh report version mismatch.")
        guard(root)
        return 0, {"result": "INSTALLED", "backup": b, "before": before,
                   "after": manifest(active(root)), "report": report}
    except (FixtureError, OSError, ValueError) as exc:
        try:
            report = restore(root, b, fault)
            after = manifest(active(root))
            if after != before or report["version"] != old_report["version"]:
                raise FixtureError("Rollback verification mismatch.")
            return 4, {"result": "POSTCHECK_FAILED_ROLLED_BACK", "error": str(exc),
                       "backup": b, "before": before, "after": after, "report": report,
                       "attempted_report": attempted}
        except (FixtureError, OSError, ValueError) as rollback_error:
            return 5, {"result": "ROLLBACK_FAILED", "error": str(exc),
                       "rollback_error": str(rollback_error), "backup": b,
                       "before": before, "attempted_report": attempted, "manual_review_required": True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("init", "install", "restore", "status"))
    p.add_argument("root", type=Path)
    p.add_argument("--version", choices=VERSIONS, default="candidate")
    p.add_argument("--fault", choices=("build", "postcheck", "rollback"))
    p.add_argument("--backup")
    a = p.parse_args()
    try:
        root = root_path(a.root)
        if a.action == "init":
            code, result = 0, init(root)
        else:
            with locked(root):
                if a.action == "install":
                    code, result = install(root, a.version, a.fault)
                elif a.action == "restore":
                    if not a.backup:
                        raise FixtureError("Restore requires --backup ID.")
                    code, result = 0, {"result": "RESTORED", "report": restore(root, a.backup),
                                      "after": manifest(active(root))}
                else:
                    code, result = 0, {"result": "STATUS", "report": mock_service(active(root), "status"),
                                      "active": manifest(active(root))}
    except (FixtureError, OSError, ValueError) as exc:
        code, result = 2, {"result": "REFUSED", "error": str(exc)}
    print(json.dumps(result, indent=2, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())

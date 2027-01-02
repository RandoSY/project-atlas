#!/usr/bin/env python3
"""Synthetic storage finalization regressions; no BLE or network.

Usage: python3 -B test_storage_finalization.py /path/to/disposable-copy/pi
Independent oracles: SQLite authorizer/trigger, separate read-only connection,
exclusive report path, file absence and closed-connection exception.
"""
import contextlib
import json
from pathlib import Path
import sqlite3
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

if len(sys.argv) != 2:
    raise SystemExit(__doc__)
sys.path.insert(0, str(Path(sys.argv.pop()).resolve()))
import ias_pinetime as p

PACKETS = {
    "heart_rate": b"\x00\x47",
    "battery": b"\x52",
    "steps": struct.pack("<I", 1000),
    "motion": struct.pack("<hhh", 0, 0, 1024),
}


class StorageFinalization(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dbpath = Path(tmp.name) / "synthetic.sqlite3"
        self.reportpath = Path(tmp.name) / "report.json"
        self.rec = p.Recorder(self.dbpath, "simulated", "SYNTHETIC")
        # Even baseline's leaking close is cleaned by the test harness.
        self.addCleanup(self.rec.db.close)
        self.rec.status("connecting")  # committed anchor, independently checked

    def stored(self):
        with contextlib.closing(sqlite3.connect(
                self.dbpath.as_uri() + "?mode=ro", uri=True)) as db:
            return db.execute("SELECT kind,quality FROM observations ORDER BY id").fetchall()

    def populate(self):
        for kind, data in PACKETS.items():
            self.rec.packet(kind, data, "notify")

    def reject_report(self):
        try:
            result = self.rec.report(self.reportpath, 1, True)
            outcome = "returned " + str(result)
        except sqlite3.Error as exc:
            outcome = type(exc).__name__
        document = (json.loads(self.reportpath.read_text())
                    if self.reportpath.exists() else None)
        stream = document["stream_result"] if document else "no report"
        print("report outcome:", outcome, stream, "committed rows:", self.stored(), flush=True)
        self.assertIn(outcome, ("DatabaseError", "IntegrityError", "OperationalError"))
        self.assertFalse(self.reportpath.exists())

    def assert_closed(self):
        try:
            self.rec.db.execute("SELECT 1")
        except sqlite3.ProgrammingError as exc:
            print("close outcome:", str(exc), flush=True)
            return
        self.fail("SQLite connection still open after failed close")

    def test_rejected_insert_cannot_certify_unstored_notification(self):
        self.rec.db.execute(
            "CREATE TEMP TRIGGER reject_hr BEFORE INSERT ON observations "
            "WHEN NEW.kind='heart_rate' BEGIN "
            "SELECT RAISE(ABORT, 'synthetic insert rejected'); END")
        for kind in ("battery", "steps", "motion"):
            self.rec.packet(kind, PACKETS[kind], "notify")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "synthetic insert rejected"):
            self.rec.packet("heart_rate", PACKETS["heart_rate"], "notify")
        self.reject_report()
        self.rec.close()
        self.assert_closed()
        self.assertEqual(self.stored(), [("status", "status")])

    def test_transient_commit_failure_cannot_be_certified_by_later_retry(self):
        self.populate()
        commits = []
        def authorize(action, arg1, _arg2, _db, _source):
            if action == sqlite3.SQLITE_TRANSACTION and arg1 == "COMMIT":
                commits.append(arg1)
                if len(commits) == 1:
                    return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK
        self.rec.db.set_authorizer(authorize)
        with self.assertRaisesRegex(sqlite3.DatabaseError, "not authorized"):
            self.rec.flush()
        self.assertEqual(self.stored(), [("status", "status")])
        self.reject_report()
        self.rec.close()
        self.assert_closed()
        self.assertEqual(commits, ["COMMIT"])
        self.assertEqual(self.stored(), [("status", "status")])

    def test_persistent_commit_failure_on_close_releases_connection(self):
        # Set up a real deferred constraint, violated inside the batch.
        self.rec.db.execute("PRAGMA foreign_keys=ON")
        self.rec.db.executescript(
            "CREATE TABLE parent(id INTEGER PRIMARY KEY);"
            "CREATE TABLE child(ref INTEGER REFERENCES parent(id) "
            "DEFERRABLE INITIALLY DEFERRED);"
            "CREATE TEMP TRIGGER reject_commit AFTER INSERT ON observations "
            "WHEN NEW.kind='heart_rate' BEGIN INSERT INTO child VALUES(99); END;")
        self.populate()  # successful INSERT, actual COMMIT must fail
        with self.assertRaisesRegex(sqlite3.IntegrityError, "FOREIGN KEY constraint failed"):
            self.rec.close()
        self.assert_closed()
        self.assertEqual(self.stored(), [("status", "status")])

    def test_after_failed_commit_no_additional_status_can_appear(self):
        self.populate()
        self.rec.db.set_authorizer(
            lambda action, arg1, *_: sqlite3.SQLITE_DENY
            if action == sqlite3.SQLITE_TRANSACTION and arg1 == "COMMIT"
            else sqlite3.SQLITE_OK)
        with self.assertRaises(sqlite3.DatabaseError):
            self.rec.flush()
        # Make real DB writes possible again; the failed run must still be terminal.
        self.rec.db.set_authorizer(None)
        rows_before = self.rec.db.execute("SELECT count(*) FROM observations").fetchone()[0]
        try:
            self.rec.status("stopped")
            outcome = "status accepted"
        except sqlite3.Error as exc:
            outcome = type(exc).__name__
        rows_after = self.rec.db.execute("SELECT count(*) FROM observations").fetchone()[0]
        print("post-fault status:", outcome, "local rows before/after:", rows_before,
              rows_after, "committed:", self.stored(), flush=True)
        self.assertEqual(outcome, "DatabaseError")
        self.assertEqual(rows_before, rows_after)
        self.rec.close()
        self.assertEqual(self.stored(), [("status", "status")])

    def test_cli_stopped_status_failure_exits_without_certificate(self):
        # Exercise the real CLI orchestration and simulator, with a temporary
        # fixture trigger rejecting only the final status INSERT.
        dbpath = self.dbpath.with_name("cli.sqlite3")
        reportpath = self.reportpath.with_name("cli.json")
        original = p.Recorder
        recorders = []
        def create(*args, **kwargs):
            rec = original(*args, **kwargs)
            self.addCleanup(rec.db.close)
            recorders.append(rec)
            rec.db.execute(
                "CREATE TEMP TRIGGER reject_stop BEFORE INSERT ON observations "
                "WHEN NEW.kind='status' AND json_extract(NEW.payload_json, '$.state')='stopped' "
                "BEGIN SELECT RAISE(ABORT, 'synthetic final status rejected'); END")
            return rec
        argv = ["ias_pinetime.py", "collect", "--simulate", "--duration", "0.1",
                "--db", str(dbpath), "--report", str(reportpath)]
        with patch.object(p, "Recorder", side_effect=create), patch.object(sys, "argv", argv):
            with self.assertRaisesRegex(sqlite3.IntegrityError, "synthetic final status rejected"):
                p.main()
        doc = json.loads(reportpath.read_text()) if reportpath.exists() else None
        with contextlib.closing(sqlite3.connect(dbpath.as_uri() + "?mode=ro", uri=True)) as db:
            rows = db.execute("SELECT kind FROM observations ORDER BY id").fetchall()
        print("CLI final status rejection:", doc["stream_result"] if doc else "no report",
              "committed kinds:", rows, flush=True)
        self.assertFalse(reportpath.exists())
        self.assertEqual(rows, [("status",), ("status",)])
        self.assertEqual(len(recorders), 1)
        with self.assertRaises(sqlite3.ProgrammingError):
            recorders[0].db.execute("SELECT 1")

    def test_clean_run_still_writes_pass_and_committed_rows(self):
        self.populate()
        self.rec.status("stopped")
        self.assertTrue(self.rec.report(self.reportpath, 1, True))
        doc = json.loads(self.reportpath.read_text())
        self.assertEqual((doc["stream_result"], doc["complete"], doc["synthetic"]),
                         ("PASS", True, True))
        self.rec.close()
        self.assert_closed()
        self.assertEqual(self.stored(),
                         [("status", "status")] +
                         [(name, "notification") for name in PACKETS] +
                         [("status", "status")])


if __name__ == "__main__":
    unittest.main(verbosity=2)

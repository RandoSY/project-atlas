"""CLI integration checks with independent SHA-256 and fixed report expectations."""
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().with_name("fixture.py")
FILES = ("source.json", "program.bin", "template.html", "config.json")
WARNING = "SYNTHETIC DATA — NOT A REAL IAS REPORT"


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        # Direct /tmp child; init itself must create it.
        self.root = Path(tempfile.mkdtemp(prefix="ias-m2-"))
        self.root.rmdir()
        self.addCleanup(lambda: shutil.rmtree(self.root, ignore_errors=True))
        _, self.initial = self.call("init", 0)
        self.before = self.snapshot()
        self.ledger = (self.root / "ledger.txt").read_bytes()
        self.assertEqual(self.ledger, b"synthetic-day,1,fixed-ledger-row\n")
        self.check_report(self.initial["report"], "baseline")

    def call(self, action, code, *args):
        p = subprocess.run([sys.executable, "-B", str(CLI), action, str(self.root), *args],
                           capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        result = json.loads(p.stdout)
        print(f"{action} {args}: exit={p.returncode} {result['result']}", flush=True)
        return p.returncode, result

    def pointer(self):
        return (self.root / "active.txt").read_text().strip()

    def sha(self, path):
        return subprocess.check_output(["sha256sum", str(path)], text=True).split()[0]

    def snapshot(self, directory=None):
        d = directory or self.root / "generations" / self.pointer()
        return {n: self.sha(d / n) for n in FILES}

    def check_report(self, report, version, captured=True):
        self.assertEqual(report["version"], version)
        self.assertEqual(report["status"], "healthy")
        self.assertEqual(report["warning"], WARNING)
        self.assertIs(report["test"], True)
        self.assertEqual(report["delivery"], "offline_capture_only")
        self.assertEqual(report["html"], f"<p>TEST ONLY | {version} | healthy | {WARNING}</p>\n")
        if captured:
            p = self.root / "captures" / (report["nonce"] + ".json")
            self.assertEqual(json.loads(p.read_bytes()), report)
        print(f"report={report['html'].strip()} delivery={report['delivery']}", flush=True)

    def unchanged_ledger(self):
        self.assertEqual((self.root / "ledger.txt").read_bytes(), self.ledger)

    def install(self):
        _, result = self.call("install", 0)
        self.assertEqual(result["result"], "INSTALLED")
        self.check_report(result["report"], "candidate")
        actual = self.snapshot()
        self.assertEqual(actual, result["after"])
        self.assertNotEqual(actual["source.json"], self.before["source.json"])
        self.assertNotEqual(actual["program.bin"], self.before["program.bin"])
        backup = self.root / "backups" / result["backup"]
        self.assertEqual(self.snapshot(backup / "files"), self.before)
        self.assertEqual(json.loads((backup / "manifest.json").read_bytes()), self.before)
        self.unchanged_ledger()
        print("before=" + json.dumps(self.before, sort_keys=True), flush=True)
        print("after=" + json.dumps(actual, sort_keys=True), flush=True)
        return result

    def test_install_backup_and_offline_report(self):
        self.install()

    def test_repeat_is_verified_no_change(self):
        result = self.install()
        before, pointer = self.snapshot(), self.pointer()
        count = len(list((self.root / "backups").iterdir()))
        _, repeat = self.call("install", 0)
        self.assertEqual(repeat["result"], "NO_CHANGE")
        self.assertEqual(self.pointer(), pointer)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(len(list((self.root / "backups").iterdir())), count)
        self.assertNotEqual(repeat["report"]["nonce"], result["report"]["nonce"])
        self.check_report(repeat["report"], "candidate")
        self.unchanged_ledger()

    def test_failed_build_keeps_previous_active(self):
        pointer = self.pointer()
        _, result = self.call("install", 3, "--fault", "build")
        self.assertEqual(result["result"], "STAGE_FAILED_ACTIVE_UNCHANGED")
        self.assertEqual(self.pointer(), pointer)
        self.assertEqual(self.snapshot(), self.before)
        self.assertEqual(result["before"], result["after"])
        self.assertFalse(list((self.root / "backups").iterdir()))
        self.check_report(result["report"], "baseline", captured=False)
        self.unchanged_ledger()

    def test_failed_postcheck_auto_restores_files_and_mock_service(self):
        _, result = self.call("install", 4, "--fault", "postcheck")
        self.assertEqual(result["result"], "POSTCHECK_FAILED_ROLLED_BACK")
        self.check_report(result["attempted_report"], "candidate")
        self.check_report(result["report"], "baseline")
        self.assertNotEqual(result["attempted_report"]["nonce"], result["report"]["nonce"])
        self.assertEqual(self.snapshot(), self.before)
        self.assertEqual(result["before"], result["after"])
        _, check = self.call("status", 0)
        self.check_report(check["report"], "baseline", captured=False)
        self.unchanged_ledger()
        print("rollback digests=" + json.dumps(self.snapshot(), sort_keys=True), flush=True)

    def test_rollback_failure_is_explicit_and_manual_restore_works(self):
        _, result = self.call("install", 5, "--fault", "rollback")
        self.assertEqual(result["result"], "ROLLBACK_FAILED")
        self.assertIs(result["manual_review_required"], True)
        self.assertIn("Injected rollback failure", result["rollback_error"])
        self.check_report(result["attempted_report"], "candidate")
        self.assertNotEqual(self.snapshot(), self.before)
        _, restored = self.call("restore", 0, "--backup", result["backup"])
        self.check_report(restored["report"], "baseline")
        self.assertEqual(self.snapshot(), self.before)
        self.unchanged_ledger()

    def test_separately_callable_restore(self):
        result = self.install()
        _, restored = self.call("restore", 0, "--backup", result["backup"])
        self.check_report(restored["report"], "baseline")
        self.assertEqual(self.snapshot(), self.before)
        self.unchanged_ledger()

    def test_corrupted_backup_refused_before_switch(self):
        result = self.install()
        active = self.snapshot()
        path = self.root / "backups" / result["backup"] / "files" / "template.html"
        path.write_bytes(b"corrupted fixture only")
        _, refused = self.call("restore", 2, "--backup", result["backup"])
        self.assertIn("Backup digest mismatch", refused["error"])
        self.assertEqual(self.snapshot(), active)
        self.unchanged_ledger()

    def test_guard_refuses_symlink(self):
        link = self.root / "extra-link"
        link.symlink_to("ledger.txt")
        _, result = self.call("install", 2)
        self.assertIn("symlink", result["error"])
        self.assertEqual(self.snapshot(), self.before)
        self.unchanged_ledger()

    def test_guard_refuses_existing_unmarked_directory(self):
        with tempfile.TemporaryDirectory(prefix="ias-m2-") as path:
            p = subprocess.run([sys.executable, "-B", str(CLI), "install", path],
                               capture_output=True, text=True, timeout=10)
            self.assertEqual(p.returncode, 2)
            self.assertIn("marker missing", json.loads(p.stdout)["error"])
            self.assertFalse(list(Path(path).iterdir()))
            print("unmarked directory refused, exit=2; remained empty", flush=True)


if __name__ == "__main__":
    outcome = unittest.main(verbosity=2, exit=False).result
    print("Linux ru_maxrss KiB: test runner =", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
          "; largest waited child =", resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, flush=True)
    sys.exit(not outcome.wasSuccessful())

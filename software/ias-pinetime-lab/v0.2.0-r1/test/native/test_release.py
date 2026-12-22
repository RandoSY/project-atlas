"""Release provenance + manifest regression checks; no BLE hardware needed."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("profile_generator", ROOT/"tools/make_profile.py")
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)
data = json.loads((ROOT/"gatt_profile.json").read_text(encoding="utf-8"))

class ReleaseTests(unittest.TestCase):
    def test_manifest_header_unchanged(self):
        self.assertEqual(generator.render(data), (ROOT/"include/gatt_profile.hpp").read_text(encoding="utf-8"))

    def test_manifest_rejects_whitespace_odd_nonhex_and_oversize(self):
        for raw in ("ab  cd", "ab\t cd", "ab\ncd ", " ab ", "a", "xz", "aa"*65, [], None):
            with self.subTest(raw=raw):
                changed = copy.deepcopy(data)
                changed["services"][0]["characteristics"][0]["initial_hex"] = raw
                with self.assertRaises(ValueError):
                    generator.render(changed)

    def test_manifest_normalizes_valid_hex(self):
        for raw in ("", "ABcd", "AA"*64):
            changed = copy.deepcopy(data)
            changed["services"][0]["characteristics"][0]["initial_hex"] = raw
            self.assertIn(json.dumps(raw.lower()), generator.render(changed))

    def test_protocol_identity_remains_0_2_0(self):
        firmware = (ROOT/"src/main.cpp").read_text(encoding="utf-8")
        self.assertIn('#define IAS_VERSION "0.2.0"', firmware)
        self.assertIn('"IAS-EMU-01|" IAS_VERSION "|"', firmware)
        web = (ROOT/"web/bench.js").read_text(encoding="utf-8")
        self.assertIn("version = '0.2.0'", web)
        self.assertIn("distributionVersion = '0.2.0-r1'", web)

    def test_cli_release_identity_and_report(self):
        for script in ("pi/ias_pinetime.py", "tools/ble_probe.py"):
            version = subprocess.check_output([sys.executable, str(ROOT/script), "--version"], text=True)
            self.assertIn("v0.2.0-r1", version)
            self.assertIn("firmware protocol 0.2.0", version)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            subprocess.run([sys.executable, str(ROOT/"pi/ias_pinetime.py"), "collect", "--simulate", "--duration", "1", "--db", str(path/"test.sqlite3"), "--report", str(path/"test.json")], check=True, capture_output=True)
            report = json.loads((path/"test.json").read_text(encoding="utf-8"))
            self.assertEqual(report["collector"], "0.2.0")
            self.assertEqual(report["distribution_version"], "0.2.0-r1")
            self.assertEqual(report["firmware_protocol_version"], "0.2.0")
            self.assertTrue(report["synthetic"])
            self.assertEqual(report["stream_result"], "PASS")

if __name__ == "__main__":
    unittest.main()

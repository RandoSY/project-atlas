import asyncio
import contextlib
import io
import json
from pathlib import Path
import sqlite3
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import ias_pinetime as p


class DecoderTests(unittest.TestCase):
    def test_heart_rate(self):
        self.assertEqual(p.decode("heart_rate", b"\x00\x48"), {"bpm": 72})
        self.assertEqual(p.decode("heart_rate", b"\x01\x2c\x01"), {"bpm": 300})
        for bad in (b"", b"\x01\x01", b"\x00\x00", b"\x04\x48"):
            with self.assertRaises(ValueError):
                p.decode("heart_rate", bad)

    def test_battery(self):
        self.assertEqual(p.decode("battery", b"\x52"), {"percent": 82})
        with self.assertRaises(ValueError):
            p.decode("battery", b"\x65")

    def test_steps(self):
        self.assertEqual(p.decode("steps", struct.pack("<I", 1000)), {"count": 1000})
        with self.assertRaises(ValueError):
            p.decode("steps", b"\x01")

    def test_motion(self):
        v = p.decode("motion", struct.pack("<hhh", -512, 0, 1024))
        self.assertEqual((v["x_g"], v["y_g"], v["z_g"]), (-.5, 0, 1))
        self.assertAlmostEqual(v["magnitude_g"], 1.1180339887)
        with self.assertRaises(ValueError):
            p.decode("motion", b"12345")


class RecorderTests(unittest.TestCase):
    def test_freshness_invalid_and_throttle(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "observations.db"
            r = p.Recorder(path, "simulated", "test", motion_period=100)
            r.packet("heart_rate", b"\x00\x48", "read")
            self.assertEqual(r.last_notify, {})
            r.packet("heart_rate", b"\x00\x00", "notify")
            self.assertEqual(r.last_notify, {})
            r.packet("heart_rate", b"\x00\x49", "notify")
            self.assertIn("heart_rate", r.last_notify)
            for _ in range(5):
                r.packet("motion", struct.pack("<hhh", 0, 0, 1024), "notify")
            r.status("connected")
            r.close()
            with contextlib.closing(sqlite3.connect(path)) as db:
                rows = db.execute("select kind,origin,quality,payload_json from observations order by id").fetchall()
            self.assertEqual([row[2] for row in rows[:3]], ["read_freshness_unknown", "invalid", "notification"])
            self.assertEqual(sum(row[0] == "motion" for row in rows), 1)
            self.assertIn("heart_rate", json.loads(rows[-1][3])["last_valid_notification_age_s"])
            with contextlib.redirect_stdout(io.StringIO()) as out:
                p.inspect_db(path, 5)
            self.assertIn("read_freshness_unknown", out.getvalue())

    def test_simulated_drop_and_recovery(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sim.db"
            args = SimpleNamespace(simulate=True, sim_drop_after=.6, read_seconds=.3,
                                   status_seconds=.3, retry_seconds=.1, duration=2.5)
            r = p.Recorder(path, "simulated", "test")
            completed = asyncio.run(p.run_collect(args, r))
            self.assertTrue(completed)
            r.close()
            with contextlib.closing(sqlite3.connect(path)) as db:
                status = [json.loads(row[0])["state"] for row in db.execute("select payload_json from observations where kind='status' order by id")]
                sources = db.execute("select distinct source from observations").fetchall()
                kinds = db.execute("select distinct kind from observations").fetchall()
            self.assertIn("offline", status)
            self.assertIn("connected", status[status.index("offline")+1:])
            self.assertEqual(status[-1], "stopped")
            self.assertEqual(sources, [("simulated",)])
            self.assertEqual({row[0] for row in kinds}, {"status","motion","battery","steps","heart_rate"})

    def test_mock_ble_session_subscribes_reads_and_disconnects(self):
        calls = []
        packets = {
            p.UUIDS["heart_rate"]: b"\x00\x48",
            p.UUIDS["battery"]: b"\x52",
            p.UUIDS["steps"]: struct.pack("<I", 1000),
            p.UUIDS["motion"]: struct.pack("<hhh", 0, 0, 1024),
        }
        class Scanner:
            @staticmethod
            async def find_device_by_address(address, timeout):
                calls.append(("scan", address))
                return object()
        class Services:
            def get_characteristic(self, char):
                return SimpleNamespace(properties=["read", "notify"]) if char in packets else None
        class Client:
            def __init__(self, device, disconnected_callback, timeout):
                self.services = Services()
                self.is_connected = True
                self.lost = disconnected_callback
            async def __aenter__(self): return self
            async def __aexit__(self, *args): pass
            async def start_notify(self, char, callback):
                calls.append(("notify", char))
                callback(None, packets[char])
            async def read_gatt_char(self, char):
                calls.append(("read", char))
                if char == p.UUIDS["motion"]:
                    self.is_connected = False
                    self.lost(self)
                return packets[char]
        with tempfile.TemporaryDirectory() as temp:
            r = p.Recorder(Path(temp) / "mock.db", "simulated", "mock")
            args = SimpleNamespace(device="AA:BB:CC:DD:EE:FF", read_seconds=60, status_seconds=30)
            with patch.dict(sys.modules, {"bleak": SimpleNamespace(BleakClient=Client, BleakScanner=Scanner)}):
                with self.assertRaises(ConnectionError):
                    asyncio.run(p.ble_session(args, r))
            r.close()
        self.assertEqual({c[1] for c in calls if c[0] == "notify"}, set(p.UUIDS.values()))
        self.assertEqual({c[1] for c in calls if c[0] == "read"}, set(p.UUIDS.values()))

    def test_mqtt_opt_in_event_is_labeled(self):
        with tempfile.TemporaryDirectory() as temp:
            class Capture:
                def __init__(self):
                    self.events=[]
                def publish(self, event):
                    self.events.append(event)
            capture = Capture()
            r = p.Recorder(Path(temp) / "sim.db", "simulated", "test", capture)
            r.packet("battery", b"\x52", "notify")
            r.close()
            self.assertEqual(capture.events[0]["source"], "simulated")
            self.assertEqual(capture.events[0]["payload"], {"percent": 82})

    def test_mark_connected_prevents_premature_stale(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "stale.db"
            r = p.Recorder(path, "simulated", "test")
            r.session_start -= 10.0
            r.mark_connected()
            r.status("connected")
            r.close()
            with contextlib.closing(sqlite3.connect(path)) as db:
                row = db.execute("select payload_json from observations where kind='status'").fetchone()
            states = json.loads(row[0])["channel_state"]
            self.assertEqual(set(states.values()), {"waiting"})

    def test_sim_session_no_duplicate_initial_connected_status(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "nodup.db"
            args = SimpleNamespace(simulate=True, sim_drop_after=None, read_seconds=60,
                                   status_seconds=30, retry_seconds=.1, duration=0.2)
            r = p.Recorder(path, "simulated", "test")
            completed = asyncio.run(p.run_collect(args, r))
            self.assertTrue(completed)
            r.close()
            with contextlib.closing(sqlite3.connect(path)) as db:
                states = [json.loads(row[0])["state"] for row in db.execute(
                    "select payload_json from observations where kind='status' order by id")]
            self.assertEqual(states, ["connecting", "connected", "stopped"])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Synthetic IAS regression: a retired BLE callback must not revive freshness.

Usage: python3 test_session_notification_freshness.py /path/to/collector/pi
Only a mocked bleak module and temporary SQLite databases are used. No device
is discovered or connected. The baseline is expected to fail these new tests.
"""
import asyncio
import json
from pathlib import Path
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

if len(sys.argv) != 2:
    raise SystemExit(__doc__)
sys.path.insert(0, str(Path(sys.argv.pop()).resolve()))
import ias_pinetime as p

HR = p.UUIDS["heart_rate"]
PACKETS = {
    HR: b"\x00\x48",
    p.UUIDS["battery"]: b"\x52",
    p.UUIDS["steps"]: struct.pack("<I", 1000),
    p.UUIDS["motion"]: struct.pack("<hhh", 0, 0, 1024),
}


class FakeTransport:
    """Retain callback references to model late queued delivery after teardown."""
    def __init__(self):
        self.clients = []
        owner = self

        class Scanner:
            @staticmethod
            async def find_device_by_address(*_args, **_kwargs):
                return object()

        class Client:
            def __init__(self, _device, disconnected_callback, timeout):
                self.ordinal = len(owner.clients)
                self.callbacks = {}
                self.is_connected = True
                self.lost = disconnected_callback
                self.services = SimpleNamespace(
                    get_characteristic=lambda char: SimpleNamespace(properties=["read", "notify"])
                    if char in PACKETS else None
                )
                owner.clients.append(self)

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_args):
                self.is_connected = False

            async def start_notify(self, char, callback):
                self.callbacks[char] = callback
                if char == HR:
                    if self.ordinal == 0:
                        callback(None, b"\x00\x47")  # genuine session-one value: 71
                    else:
                        # Session two has not delivered any HR yet. A queued
                        # previous-session callback must be discarded.
                        owner.clients[0].callbacks[HR](None, b"\x00\x63")
                else:
                    callback(None, PACKETS[char])

            async def read_gatt_char(self, char):
                if self.ordinal == 1 and char == p.UUIDS["steps"]:
                    # An actual current-session notification must still work.
                    self.callbacks[HR](None, b"\x00\x4a")
                if char == p.UUIDS["motion"]:
                    self.is_connected = False
                    self.lost(self)
                return PACKETS[char]  # read snapshot is not freshness evidence

        self.module = SimpleNamespace(BleakClient=Client, BleakScanner=Scanner)

    async def session(self, recorder):
        args = SimpleNamespace(device="SYNTHETIC-MOCK", read_seconds=60, status_seconds=30)
        with patch.dict(sys.modules, {"bleak": self.module}):
            try:
                await asyncio.wait_for(p.ble_session(args, recorder), timeout=5)
            except ConnectionError:
                return
        raise AssertionError("mock disconnect did not terminate session")


class SessionFreshness(unittest.TestCase):
    def test_retired_callback_after_session_exit_is_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            recorder = p.Recorder(Path(d) / "test.sqlite3", "simulated", "mock")
            fake = FakeTransport()

            async def exercise():
                await fake.session(recorder)
                recorder.reset_session()
                retired = fake.clients[0]
                # Explicitly model a stale transport object whose connected flag
                # might still be true; callback lifetime must also be bounded.
                retired.is_connected = True
                retired.callbacks[HR](None, b"\x00\x63")
                self.assertNotIn("heart_rate", recorder.last_notify)

            try:
                asyncio.run(exercise())
            finally:
                recorder.close()

    def test_previous_session_not_fresh_current_session_is(self):
        with tempfile.TemporaryDirectory() as d:
            recorder = p.Recorder(Path(d) / "test.sqlite3", "simulated", "mock")
            fake = FakeTransport()

            async def exercise():
                await fake.session(recorder)
                recorder.reset_session()
                await fake.session(recorder)

            try:
                asyncio.run(exercise())
                states = [json.loads(row[0]) for row in recorder.db.execute(
                    "SELECT payload_json FROM observations WHERE kind='status' ORDER BY id"
                )]
                connected = [s for s in states if s["state"] == "connected"]
                self.assertEqual(len(connected), 2)
                notifications = [json.loads(row[0])["bpm"] for row in recorder.db.execute(
                    "SELECT payload_json FROM observations WHERE kind='heart_rate' "
                    "AND quality='notification' ORDER BY id"
                )]
                # Gather all observable discrepancies in one assertion.
                self.assertEqual(
                    (connected[1]["channel_state"]["heart_rate"],
                     connected[1]["channel_state"]["steps"],
                     notifications,
                     recorder.stats["heart_rate"]["valid"]),
                    ("waiting", "receiving", [71, 74], 2),
                )
                self.assertIn("heart_rate", recorder.last_notify)
                unknown = recorder.db.execute(
                    "SELECT count(*) FROM observations WHERE kind='heart_rate' "
                    "AND quality='read_freshness_unknown'"
                ).fetchone()[0]
                self.assertEqual(unknown, 2)
            finally:
                recorder.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)

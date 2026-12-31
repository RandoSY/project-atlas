#!/usr/bin/env python3
"""Synthetic sessions only: cancellation, partial subscribe, terminal SQLite fault.

Usage: python3 -B test_session_faults.py /path/to/disposable-collector/pi
Uses mock bleak and temporary SQLite databases, never scans/connects hardware.
"""
import asyncio
import json
from pathlib import Path
import sqlite3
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
BATTERY = p.UUIDS["battery"]
MOTION = p.UUIDS["motion"]
PACKETS = {
    HR: b"\x00\x47", BATTERY: b"\x52",
    p.UUIDS["steps"]: struct.pack("<I", 1000),
    MOTION: struct.pack("<hhh", 0, 0, 1024),
}
ARGS = SimpleNamespace(device="SYNTHETIC-MOCK", read_seconds=60,
                       status_seconds=30, retry_seconds=.001, simulate=False)
SQL_FAILURE = "synthetic notification insert rejected"


class RetryObserved(BaseException):
    """Test sentinel: a retry after a storage fault is an immediate failure."""


class MockTransport:
    def __init__(self, scenario):
        self.scans = 0
        self.clients = []
        self.battery_started = asyncio.Event()
        owner = self

        class Scanner:
            @staticmethod
            async def find_device_by_address(*_args, **_kwargs):
                owner.scans += 1
                if owner.scans > 1:
                    raise RetryObserved("retry attempted after local SQLite failure")
                return object()

        class Client:
            def __init__(self, _device, disconnected_callback, timeout):
                self.is_connected = True
                self.lost = disconnected_callback
                self.callbacks = {}
                self.exits = 0
                self.services = SimpleNamespace(
                    get_characteristic=lambda char: SimpleNamespace(properties=["read", "notify"])
                    if char in PACKETS else None
                )
                owner.clients.append(self)

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_args):
                self.exits += 1
                # Deliberately invoke an already queued notification before the
                # mock backend clears its connected flag. This is teardown, not
                # a new sample. The real BLE backend is not exercised.
                if scenario in ("partial", "cancel"):
                    self.callbacks[HR](None, b"\x00\x63")
                self.is_connected = False

            async def start_notify(self, char, callback):
                self.callbacks[char] = callback
                if scenario == "partial" and char == BATTERY:
                    raise RuntimeError("injected subscribe failure")
                if scenario == "cancel" and char == BATTERY:
                    owner.battery_started.set()
                    await asyncio.Event().wait()
                if scenario == "sql-read" and char == HR:
                    return  # first HR notification occurs during later read
                callback(None, PACKETS[char])
                if scenario == "sql-transport" and char == HR:
                    raise ConnectionError("injected simultaneous transport failure")

            async def read_gatt_char(self, char):
                if char == MOTION:
                    if scenario == "sql-read":
                        self.callbacks[HR](None, b"\x00\x48")
                    self.is_connected = False
                    self.lost(self)
                return PACKETS[char]

        self.module = SimpleNamespace(BleakClient=Client, BleakScanner=Scanner)


class SessionFaults(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.rec = p.Recorder(Path(temp.name) / "synthetic.sqlite3", "simulated", "mock")
        self.addCleanup(self.rec.close)

    def reject_hr_notifications(self):
        # Real SQLite INSERT rejection in a synthetic DB, not an exception
        # fabricated by replacing collector.packet(). Other DB writes work.
        self.rec.db.execute(
            "CREATE TEMP TRIGGER reject_hr BEFORE INSERT ON observations "
            "WHEN NEW.kind='heart_rate' AND NEW.quality='notification' "
            "BEGIN SELECT RAISE(ABORT, 'synthetic notification insert rejected'); END"
        )

    def states(self):
        return [json.loads(row[0])["state"]
                for row in self.rec.db.execute(
                    "SELECT payload_json FROM observations WHERE kind='status' ORDER BY id")]

    def hr(self):
        return [json.loads(row[0])["bpm"]
                for row in self.rec.db.execute(
                    "SELECT payload_json FROM observations WHERE kind='heart_rate' "
                    "AND quality='notification' ORDER BY id")]

    def assert_retired(self, fake):
        client = fake.clients[0]
        self.assertEqual(client.exits, 1)
        # After exit, even a stale backend connected flag cannot revive it.
        self.rec.reset_session()
        client.is_connected = True
        client.callbacks[HR](None, b"\x00\x64")
        observed = (self.hr(), self.rec.stats["heart_rate"]["valid"],
                    "heart_rate" in self.rec.last_notify, self.states())
        print("retirement observed:", observed, flush=True)
        self.assertEqual(observed, ([71], 1, False, []))

    def test_partial_subscription_failure_retires_callbacks_during_and_after_exit(self):
        async def exercise():
            fake = MockTransport("partial")
            with patch.dict(sys.modules, {"bleak": fake.module}):
                with self.assertRaisesRegex(RuntimeError, "injected subscribe failure"):
                    await asyncio.wait_for(p.ble_session(ARGS, self.rec), 2)
            self.assert_retired(fake)
        asyncio.run(exercise())

    def test_cancellation_while_subscribing_retires_callbacks(self):
        async def exercise():
            fake = MockTransport("cancel")
            with patch.dict(sys.modules, {"bleak": fake.module}):
                task = asyncio.create_task(p.ble_session(ARGS, self.rec))
                try:
                    await asyncio.wait_for(fake.battery_started.wait(), 2)
                    task.cancel()
                    with self.assertRaises(asyncio.CancelledError):
                        await asyncio.wait_for(task, 2)
                finally:
                    if not task.done():
                        task.cancel()
                        await asyncio.gather(task, return_exceptions=True)
            self.assertTrue(task.cancelled())
            self.assert_retired(fake)
        asyncio.run(exercise())

    def test_sqlite_failure_during_subscription_is_fatal_not_retried(self):
        self.reject_hr_notifications()
        async def exercise():
            fake = MockTransport("sql-subscribe")
            exception = None
            with patch.dict(sys.modules, {"bleak": fake.module}):
                try:
                    await asyncio.wait_for(p.collect_loop(ARGS, self.rec), 2)
                except (sqlite3.Error, RetryObserved) as exc:
                    exception = exc
            observed = (type(exception).__name__, str(exception), fake.scans,
                        self.states(), self.hr())
            print("subscription storage fault observed:", observed, flush=True)
            self.assertEqual(observed, ("IntegrityError", SQL_FAILURE, 1, ["connecting"], []))
        asyncio.run(exercise())

    def test_sqlite_failure_during_last_read_wins_over_disconnect(self):
        self.reject_hr_notifications()
        async def exercise():
            fake = MockTransport("sql-read")
            exception = None
            with patch.dict(sys.modules, {"bleak": fake.module}):
                try:
                    await asyncio.wait_for(p.ble_session(ARGS, self.rec), 2)
                except Exception as exc:
                    exception = exc
            after_fault = self.rec.db.execute(
                "SELECT count(*) FROM observations WHERE kind='motion' AND origin='read'"
            ).fetchone()[0]
            observed = (type(exception).__name__, str(exception), fake.scans,
                        self.states(), self.hr(), after_fault)
            print("read-disconnect storage fault observed:", observed, flush=True)
            self.assertEqual(observed, ("IntegrityError", SQL_FAILURE, 1,
                                        ["connected"], [], 0))
        asyncio.run(exercise())

    def test_sqlite_failure_wins_over_simultaneous_start_notify_error(self):
        self.reject_hr_notifications()
        async def exercise():
            fake = MockTransport("sql-transport")
            exception = None
            with patch.dict(sys.modules, {"bleak": fake.module}):
                try:
                    await asyncio.wait_for(p.ble_session(ARGS, self.rec), 2)
                except Exception as exc:
                    exception = exc
            observed = (type(exception).__name__, str(exception), self.states(), self.hr())
            print("simultaneous storage and transport fault observed:", observed, flush=True)
            self.assertEqual(observed, ("IntegrityError", SQL_FAILURE, [], []))
        asyncio.run(exercise())


if __name__ == "__main__":
    unittest.main(verbosity=2)

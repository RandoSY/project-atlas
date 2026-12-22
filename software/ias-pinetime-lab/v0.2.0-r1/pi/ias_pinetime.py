#!/usr/bin/env python3
"""IAS PineTime isolated proof of concept (Python 3.11+)."""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import datetime as dt
import json
import logging
import math
import os
from pathlib import Path
import signal
import sqlite3
import struct
import time
import uuid

DISTRIBUTION_VERSION = "0.2.0-r1"
FIRMWARE_PROTOCOL_VERSION = "0.2.0"
LOG = logging.getLogger("ias-pinetime")
UUIDS = {
    "heart_rate": "00002a37-0000-1000-8000-00805f9b34fb",
    "battery": "00002a19-0000-1000-8000-00805f9b34fb",
    "steps": "00030001-78fc-48fe-8e23-433b3a1942d0",
    "motion": "00030002-78fc-48fe-8e23-433b3a1942d0",
}
SCHEMA = """
CREATE TABLE IF NOT EXISTS observations (
    id INTEGER PRIMARY KEY,
    received_utc TEXT NOT NULL,
    run_id TEXT NOT NULL,
    source TEXT NOT NULL CHECK(source IN ('emulator','simulated')),
    device TEXT NOT NULL,
    kind TEXT NOT NULL,
    origin TEXT NOT NULL,
    quality TEXT NOT NULL,
    payload_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS obs_kind_source ON observations(source,kind,id);
"""


def utc_now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds")


def decode(kind: str, packet: bytes) -> dict:
    """Decode a documented GATT payload. Invalid data is not a zero value."""
    if kind == "heart_rate":
        if not packet:
            raise ValueError("missing HR flags")
        flags = packet[0]
        width = 2 if flags & 1 else 1
        if len(packet) < 1 + width:
            raise ValueError("truncated HR value")
        bpm = int.from_bytes(packet[1:1 + width], "little")
        if bpm == 0 or ((flags & 4) and not (flags & 2)):
            raise ValueError("HR unavailable or sensor contact not detected")
        return {"bpm": bpm}
    if kind == "battery":
        if len(packet) != 1 or packet[0] > 100:
            raise ValueError("invalid battery percentage")
        return {"percent": packet[0]}
    if kind == "steps":
        if len(packet) != 4:
            raise ValueError("step count must be uint32")
        return {"count": struct.unpack("<I", packet)[0]}
    if kind == "motion":
        if len(packet) != 6:
            raise ValueError("motion must contain 3 int16 values")
        raw = struct.unpack("<hhh", packet)
        x, y, z = (v / 1024 for v in raw)
        return {"x_g": x, "y_g": y, "z_g": z,
                "magnitude_g": math.sqrt(x*x + y*y + z*z)}
    raise ValueError("unknown metric")


class Recorder:
    def __init__(self, path, source, device, mqtt=None, motion_period=1.0):
        path = Path(path).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=NORMAL")
        self.db.execute("PRAGMA busy_timeout=5000")
        self.db.executescript(SCHEMA)
        self.source, self.device = source, device
        self.run_id = uuid.uuid4().hex
        self.mqtt = mqtt
        self.motion_period = motion_period
        self.last_motion = float("-inf")
        self.last_notify = {}
        self.stats = {k: dict(valid=0, invalid=0, gaps=0, max_gap_s=0) for k in UUIDS}
        self.outages=0
        self.build=None
        self.started=time.monotonic()
        self.session_start=self.started
        self.last_any={}
        self.max_rss_kib=0
        self.min_available_kib=None
        self._dirty=False
        self._last_commit=self.started
        self._commit_interval=2.0
        self.sample_memory()

    def flush(self):
        if self._dirty:
            self.db.commit()
            self._dirty=False
            self._last_commit=time.monotonic()

    def mark_connected(self):
        self.session_start=time.monotonic()

    def sample_memory(self):
        if not Path('/proc/self/status').exists():return
        for line in Path('/proc/self/status').read_text().splitlines():
            if line.startswith('VmHWM:'):self.max_rss_kib=max(self.max_rss_kib,int(line.split()[1]))
        for line in Path('/proc/meminfo').read_text().splitlines():
            if line.startswith('MemAvailable:'):
                x=int(line.split()[1])
                self.min_available_kib=x if self.min_available_kib is None else min(x,self.min_available_kib)

    def report(self, path, duration, completed):
        self.flush()
        self.sample_memory()
        elapsed=time.monotonic()-self.started
        for k,v in self.stats.items():
            v['hz']=round(v['valid']/max(elapsed,0.001),4)
            v['end_age_s']=round(time.monotonic()-self.last_any[k],2) if k in self.last_any else None
        ok=completed and not self.outages and all(v['valid'] and not v['invalid'] and not v['gaps']
            and v['end_age_s']<=(30 if k=='battery' else 3) for k,v in self.stats.items())
        memory='UNAVAILABLE'
        if self.max_rss_kib and self.min_available_kib is not None:
            memory='PASS' if self.max_rss_kib<=102400 and self.min_available_kib>=153600 else 'REVIEW'
        report=dict(memory_budget=memory,collector=FIRMWARE_PROTOCOL_VERSION,distribution_version=DISTRIBUTION_VERSION,firmware_protocol_version=FIRMWARE_PROTOCOL_VERSION,instrument_build=self.build,synthetic=True,source=self.source,device=self.device,run_id=self.run_id,
            ended=utc_now(),duration_s=duration,elapsed_s=round(elapsed,2),complete=completed,
            stream_result='PASS' if ok else 'FAIL' if completed else 'INCOMPLETE',
            offline_events=self.outages,channels=self.stats,peak_rss_kib=self.max_rss_kib or None,
            min_available_kib=self.min_available_kib)
        with open(path,'x',encoding='utf-8') as out:json.dump(report,out,indent=2)
        print('Saved',path,report['stream_result'])
        return ok

    def event(self, kind, origin, quality, payload):
        event = dict(received_utc=utc_now(), run_id=self.run_id,
                     source=self.source, device=self.device, kind=kind,
                     origin=origin, quality=quality, payload=payload)
        self.db.execute(
            "INSERT INTO observations(received_utc,run_id,source,device,kind,"
            "origin,quality,payload_json) VALUES(?,?,?,?,?,?,?,?)",
            (event["received_utc"], self.run_id, self.source, self.device,
             kind, origin, quality, json.dumps(payload, separators=(",", ":"))))
        self._dirty=True
        if kind == "status" or time.monotonic() - self._last_commit >= self._commit_interval:
            self.flush()
        if self.mqtt:
            self.mqtt.publish(event)

    def status(self, state, **extra):
        self.sample_memory()
        if state=='offline':self.outages+=1
        age = {k: round(time.monotonic() - v, 1)
               for k, v in self.last_notify.items()}
        states={}
        for k in UUIDS:
            elapsed=time.monotonic()-self.last_notify.get(k,self.session_start)
            states[k]=state if state!='connected' else ('stale' if elapsed>(30 if k=='battery' else 3)
                else 'receiving' if k in age else 'waiting')
        self.event("status", "collector", "status",
                   {"state": state, "channel_state":states, "peak_rss_kib": self.max_rss_kib, "min_available_kib": self.min_available_kib, "last_valid_notification_age_s": age, **extra})
        LOG.info("%s %s", self.source, state)

    def reset_session(self):
        self.session_start=time.monotonic()
        self.last_notify.clear()
        self.last_motion = float("-inf")

    def packet(self, kind, data, origin):
        now = time.monotonic()
        try:
            payload = decode(kind, bytes(data))
        except ValueError as exc:
            self.stats[kind]['invalid']+=1
            self.event(kind, origin, "invalid", {"reason": str(exc),"hex":bytes(data).hex()})
            return
        if origin == "notify":
            stat=self.stats[kind]
            stat['valid']+=1
            if kind in self.last_any:
                gap=now-self.last_any[kind]
                stat['max_gap_s']=max(stat['max_gap_s'],round(gap,3))
                if gap>(30 if kind=='battery' else 3):stat['gaps']+=1
            self.last_any[kind]=now
            self.last_notify[kind] = now
            if kind == "motion":
                if now - self.last_motion < self.motion_period:
                    return
                self.last_motion = now
        quality = "notification" if origin == "notify" else "read_freshness_unknown"
        self.event(kind, origin, quality, payload)

    def close(self):
        self.flush()
        self.db.close()


async def scan(seconds):
    from bleak import BleakScanner
    results = await BleakScanner.discover(timeout=seconds, return_adv=True)
    print("Address / identifier         Advertised name           RSSI")
    for device, adv in results.values():
        print(f"{device.address:<28} {adv.local_name or device.name or '(unnamed)':<25} {adv.rssi}")


async def ble_session(args, recorder):
    from bleak import BleakClient, BleakScanner
    device = await BleakScanner.find_device_by_address(args.device, timeout=10)
    if device is None:
        raise ConnectionError("configured watch was not discovered")
    disconnected = asyncio.Event()
    loop = asyncio.get_running_loop()
    def lost(_client):
        loop.call_soon_threadsafe(disconnected.set)

    async with BleakClient(device, disconnected_callback=lost, timeout=15) as client:
        if recorder.source=='emulator':
            ident=bytes(await client.read_gatt_char('00002a25-0000-1000-8000-00805f9b34fb')).decode(errors='replace')
            if not ident.startswith(f'IAS-EMU-01|{FIRMWARE_PROTOCOL_VERSION}|'):
                raise RuntimeError('Expected a distinct-name IAS emulator v0.2.0')
            recorder.build=ident
        missing = [name for name, char in UUIDS.items()
                   if client.services.get_characteristic(char) is None]
        if missing:
            raise RuntimeError("missing GATT characteristics: " + ", ".join(missing))
        # Supervise asynchronous callback errors instead of silently losing logging.
        callback_fault = loop.create_future()
        def receive(kind, data):
            try:
                recorder.packet(kind, data, "notify")
            except Exception as exc:
                if not callback_fault.done():
                    callback_fault.set_result(exc)
        for kind, char in UUIDS.items():
            await client.start_notify(char, lambda _, data, k=kind: receive(k, data))
        recorder.mark_connected()
        recorder.status("connected", transport="ble",instrument_build=recorder.build)
        next_status = time.monotonic() + args.status_seconds
        next_read = 0.0
        while client.is_connected and not disconnected.is_set():
            if callback_fault.done():
                raise RuntimeError("notification processing failed") from callback_fault.result()
            now = time.monotonic()
            if now >= next_read:
                # Snapshots can be cached; never treat these as fresh samples.
                for kind, char in UUIDS.items():
                    characteristic = client.services.get_characteristic(char)
                    if "read" in characteristic.properties:
                        try:
                            data = await asyncio.wait_for(client.read_gatt_char(char), 10)
                        except Exception as exc:
                            recorder.event(kind, "read", "unavailable",
                                           {"reason": type(exc).__name__})
                            if not client.is_connected:
                                raise ConnectionError("lost during read") from exc
                            continue
                        recorder.packet(kind, data, "read")
                next_read = time.monotonic() + args.read_seconds
            if now >= next_status:
                recorder.status("connected", transport="ble",instrument_build=recorder.build)
                next_status = time.monotonic() + args.status_seconds
            try:
                await asyncio.wait_for(disconnected.wait(), 0.5)
            except TimeoutError:
                pass
        raise ConnectionError("BLE link disconnected")


async def sim_session(args, recorder, drop):
    recorder.mark_connected()
    recorder.status("connected", transport="simulated")
    start = time.monotonic()
    ticks = 0
    next_status = args.status_seconds
    next_read = 0.0
    while True:
        elapsed = time.monotonic() - start
        if drop and elapsed >= args.sim_drop_after:
            raise ConnectionError("injected simulated link loss")
        packets = {
            "heart_rate": bytes((0, 72 + ticks % 5)),
            "battery": bytes((82,)),
            "steps": struct.pack("<I", 1000 + ticks // 2),
            "motion": struct.pack("<hhh", (ticks % 7 - 3) * 80, 60, 1024),
        }
        for kind, packet in packets.items():
            recorder.packet(kind, packet, "notify")
        if elapsed >= next_read:
            for kind, packet in packets.items():
                recorder.packet(kind, packet, "read")
            next_read = elapsed + args.read_seconds
        if elapsed >= next_status:
            recorder.status("connected", transport="simulated")
            next_status = elapsed + args.status_seconds
        ticks += 1
        await asyncio.sleep(0.5)


async def collect_loop(args, recorder):
    attempted_drop = False
    delay = args.retry_seconds
    while True:
        recorder.reset_session()
        recorder.status("connecting")
        started = time.monotonic()
        try:
            if args.simulate:
                drop = args.sim_drop_after is not None and not attempted_drop
                attempted_drop = attempted_drop or drop
                await sim_session(args, recorder, drop)
            else:
                await ble_session(args, recorder)
        except asyncio.CancelledError:
            raise
        except sqlite3.Error as exc:
            # A local storage failure must not be represented as a healthy link.
            LOG.error("SQLite failure: %s", exc)
            raise
        except Exception as exc:
            LOG.warning("session ended: %s", exc)
            recorder.status("offline", reason=str(exc)[:160], retry_s=delay)
            await asyncio.sleep(delay)
            delay = args.retry_seconds if time.monotonic() - started > 30 else min(delay * 2, 60)


async def run_collect(args, recorder):
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop.set)
        except NotImplementedError:
            pass
    collector = asyncio.create_task(collect_loop(args, recorder))
    waiter = asyncio.create_task(stop.wait())
    completed = False
    try:
        done, _ = await asyncio.wait({collector, waiter}, timeout=args.duration,
                                     return_when=asyncio.FIRST_COMPLETED)
        if collector in done:
            await collector
        elif not done and args.duration is not None:
            completed = True
    finally:
        collector.cancel()
        waiter.cancel()
        await asyncio.gather(collector, waiter, return_exceptions=True)
        recorder.status("stopped")
    return completed


def inspect_db(path, limit):
    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise SystemExit(f"No database: {path}")
    with contextlib.closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        print("Counts by source, measurement, origin and quality:")
        for row in db.execute("SELECT source,kind,origin,quality,count(*) "
                              "FROM observations GROUP BY 1,2,3,4 ORDER BY 1,2,3,4"):
            print(*row, sep=" | ")
        print("\nLatest records (receive time, not device sample time):")
        for row in db.execute("SELECT received_utc,source,kind,origin,quality,payload_json "
                              "FROM observations ORDER BY id DESC LIMIT ?", (limit,)):
            print(*row, sep=" | ")


def positive(value):
    x = float(value)
    if not math.isfinite(x) or x <= 0:
        raise argparse.ArgumentTypeError("must be a positive finite number")
    return x


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"IAS collector distribution v{DISTRIBUTION_VERSION} (firmware protocol {FIRMWARE_PROTOCOL_VERSION})")
    subs = parser.add_subparsers(dest="command", required=True)
    p = subs.add_parser("scan", help="discover nearby BLE advertisements")
    p.add_argument("--seconds", type=positive, default=10)
    p = subs.add_parser("collect", help="synthetic lab data only")
    p.add_argument("--device","--emulator",help="synthetic ESP32-C3 address only")
    p.add_argument("--report",type=Path,help="new JSON file for unattended stream verification")
    p.add_argument("--simulate", action="store_true")
    p.add_argument("--sim-drop-after", type=positive, help="inject one link loss (simulator only)")
    p.add_argument("--db", type=Path, help="new isolated SQLite path")
    p.add_argument("--duration", type=positive, help="stop after N seconds; default runs indefinitely")
    p.add_argument("--motion-period", type=positive, default=1.0, help="minimum seconds between stored motion notifications")
    p.add_argument("--read-seconds", type=positive, default=60)
    p.add_argument("--status-seconds", type=positive, default=30)
    p.add_argument("--retry-seconds", type=positive, default=5)
    p.add_argument("--mqtt-host", choices=["127.0.0.1", "localhost", "::1"], help="disabled in lab mode")
    p.add_argument("--mqtt-port", type=int, default=1883)
    p = subs.add_parser("inspect", help="read-only summary of a SQLite database")
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--limit", type=int, default=12)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if args.command == "inspect":
        if not 1 <= args.limit <= 1000:
            parser.error("--limit must be 1..1000")
        inspect_db(args.db, args.limit)
        return
    if args.command == "scan":
        asyncio.run(scan(args.seconds))
        return
    if args.simulate == bool(args.device):
        parser.error("specify exactly one of --simulate or --device ADDRESS")
    if args.sim_drop_after and not args.simulate:
        parser.error("--sim-drop-after requires --simulate")
    if not 1 <= args.mqtt_port <= 65535:
        parser.error("MQTT port must be 1..65535")
    source = "simulated" if args.simulate else "emulator"
    if args.mqtt_host:parser.error("MQTT is disabled in the lab collector")
    if args.report and (args.report.exists() or not args.duration):
        parser.error("use a new report path and specify --duration")
    if not args.simulate:
        try:
            import bleak  # noqa: F401
        except ImportError:
            parser.error("install requirements.txt in a virtual environment")
    db = args.db or Path(f"data/pinetime-{source}.sqlite3")
    if args.report and args.report.resolve()==db.resolve():parser.error("report must differ from database")
    if args.report:args.report.parent.mkdir(parents=True,exist_ok=True)
    db.parent.mkdir(parents=True,exist_ok=True)
    try:db.touch(exist_ok=False)
    except FileExistsError:parser.error("choose a new lab database for each run")
    mqtt = None
    recorder = None
    try:
        recorder = Recorder(db, source, args.device or "SIM-PineTime", mqtt, args.motion_period)
        done=False
        try:
            done=asyncio.run(run_collect(args, recorder))
        finally:
            if args.report:passed=recorder.report(args.report,args.duration,done)
        if args.report and not passed:raise SystemExit(1)
    finally:
        if recorder:
            recorder.close()
        if mqtt:
            mqtt.close()


if __name__ == "__main__":
    main()

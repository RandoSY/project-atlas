"""Run a trusted local ATLAS Python lesson with example data or BLE."""
import argparse
import asyncio
import csv
import json
import runpy
import time
from pathlib import Path
from atlas_robot import Robot, ExampleTransport, PROFILES, crc8


async def run(args):
    profile = PROFILES[args.model]
    client = None
    rows = []
    started = time.monotonic()
    async def log(row):
        record = dict(row, model=args.model, source="robot" if args.live else "example",
                      host_ms=round((time.monotonic()-started)*1000))
        print(json.dumps(record))
        rows.append(record)

    if args.live:
        from bleak import BleakClient, BleakScanner
        found = await BleakScanner.discover(timeout=6, return_adv=True)
        matches = [d for d,adv in found.values() if profile[0] in (adv.service_uuids or [])
                   or (args.model == "cutebot" and "micro:bit" in (adv.local_name or ""))]
        if args.address:
            matches = [d for d in matches if d.address.lower()==args.address.lower()]
        if len(matches)!=1:
            raise RuntimeError("Select one peer with --address. Discovered: "+
                               str([(d.name,d.address) for d in matches]))
        client = BleakClient(matches[0])
        queue = asyncio.Queue()
        def receive(_, value):
            queue.put_nowait(bytes(value))
        async def exchange(data, prefix, timeout):
            while not queue.empty():
                queue.get_nowait()
            char = client.services.get_characteristic(profile[2])
            await client.write_gatt_char(char,data,response="write" in char.properties)
            if prefix is None:
                return b""
            async with asyncio.timeout(timeout):
                while True:
                    packet = await queue.get()
                    if args.model=="rt0":
                        if len(packet)!=20 or crc8(packet[:-1])!=packet[-1]:
                            continue
                        if packet[:2] in (b"\x00\x04",b"\x01\x1d"):
                            raise RuntimeError("Robot stop or motor stall")
                    if packet.startswith(prefix):
                        return packet
    else:
        exchange = ExampleTransport(args.model).exchange
    robot = Robot(args.model,exchange,log)
    ready = False
    try:
        if client:
            await client.connect()
            await client.start_notify(profile[3],receive)
        print("Device:",await robot.identify())
        ready = True
        await runpy.run_path(str(args.script))["main"](robot)
    finally:
        try:
            if client and client.is_connected and ready:
                await robot.stop()
                if args.model=="rt0":
                    await robot.pen(False)
        finally:
            if client and client.is_connected:
                await client.disconnect()
            if args.csv and rows:
                with args.csv.open("w",newline="",encoding="utf-8") as f:
                    writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
                    writer.writeheader()
                    writer.writerows(rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script",type=Path)
    parser.add_argument("--model",choices=PROFILES,default="rt0")
    parser.add_argument("--live",action="store_true")
    parser.add_argument("--address")
    parser.add_argument("--csv",type=Path)
    asyncio.run(run(parser.parse_args()))

"""ATLAS robot adapters. Public distances in mm, turns clockwise in degrees."""
import asyncio
import struct
import time

ROOT_SERVICE = "48c5d828-ac2a-442d-97a3-0c9822b04979"
UART = "6e400001-b5a3-f393-e0a9-e50e24dcca9e"
ROOT_WRITE = UART.replace("0001-", "0002-")
ROOT_NOTIFY = UART.replace("0001-", "0003-")
BRIDGE = "a71a5001-c006-4210-a00a-000000000001"
BRIDGE_WRITE = BRIDGE.replace("5001-", "5002-")
BRIDGE_NOTIFY = BRIDGE.replace("5001-", "5003-")
# All three programmable chassis use the same ATLAS BLE service.
PROFILES = {
    "rt0": (ROOT_SERVICE, UART, ROOT_WRITE, ROOT_NOTIFY),
    "alvik": (BRIDGE, BRIDGE, BRIDGE_WRITE, BRIDGE_NOTIFY),
    "xrp": (BRIDGE, BRIDGE, BRIDGE_WRITE, BRIDGE_NOTIFY),
    "cutebot": (BRIDGE, BRIDGE, BRIDGE_WRITE, BRIDGE_NOTIFY),
}


def crc8(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ (7 if crc & 128 else 0)) & 255
    return crc


class Robot:
    def __init__(self, model, exchange, logger):
        self.model = model
        self.exchange = exchange
        self.log = logger
        self.sequence = 0

    async def wait(self, ms):
        await asyncio.sleep(ms / 1000)

    async def drive(self, left, right, ms):
        """Bounded wheel demand, -100..100, for 1..2000 ms. See per-model scales."""
        if not all(isinstance(v, int) for v in (left, right, ms)):
            raise ValueError("Wheel demand and milliseconds must be integers")
        if max(abs(left), abs(right)) > 100 or not 1 <= ms <= 2000:
            raise ValueError("Use -100..100 wheel demand and 1..2000 ms")
        if self.model == "rt0":
            try:
                await self.packet(1, 4, struct.pack(">ii", left, right), reply=False)
                await self.wait(ms)
            finally:
                await self.stop()
        else:
            await self.bridge(f"D {left} {right} {ms}")

    async def wall_trace(self, demand=25, ms=1000):
        """Capture onboard sonar during a bounded forward drive, then fetch its records."""
        if self.model != "cutebot" or not isinstance(demand, int) or not 1 <= demand <= 40:
            raise ValueError("Select CuteBot and a forward demand from 1 to 40")
        if not isinstance(ms, int) or not 200 <= ms <= 1500:
            raise ValueError("Use a 200..1500 ms pulse")
        async def ask(command):
            data = await self.exchange((command+"\n").encode(), b"", 4)
            text = data.decode().strip()
            if text.startswith("ERR"):
                raise RuntimeError(text)
            return text.split()
        label, number = await ask(f"W {demand} {ms}")
        if label != "N" or not 2 <= int(number) <= 32:
            raise ValueError("Invalid buffered trace count")
        samples = []
        for i in range(int(number)):
            phase, stamp, mm = await ask(f"G {i}")
            samples.append({"phase": {"B":"baseline","M":"driving","E":"settled"}[phase],
                            "time_ms": int(stamp), "range_mm": int(mm) if int(mm)>=0 else None})
        return samples

    async def stop(self):
        if self.model == "rt0":
            await self.packet(1, 4, bytes(8), reply=False)
        else:
            await self.bridge("S")

    async def bridge(self, text):
        data = await self.exchange((text+"\n").encode(), b"", 4)
        value = data.decode().strip()
        if value.startswith("ERR"):
            raise RuntimeError(value)
        if text == "I":
            if value != self.model:
                raise RuntimeError(f"Selected {self.model}, device identified as {value}")
        elif value != "OK":
            raise RuntimeError(f"Unexpected response: {value}")
        return value

    async def identify(self):
        if self.model != "rt0":
            return await self.bridge("I")
        data = await self.packet(0, 15)
        return data.rstrip(b"\0").decode(errors="replace")

    async def packet(self, dev, cmd, payload=b"", reply=True):
        if self.model != "rt0":
            raise ValueError("Root packet commands require the rt0 adapter")
        self.sequence = (self.sequence+1) % 256
        prefix = bytes([dev, cmd, self.sequence])
        body = prefix + payload.ljust(16, b"\0")
        if len(body) != 19:
            raise ValueError("Root payload must fit 16 bytes")
        data = await self.exchange(body + bytes([crc8(body)]), prefix if reply else None, 20)
        if reply:
            if len(data) != 20 or crc8(data[:-1]) != data[-1] or data[:3] != prefix:
                raise ValueError("Invalid Root response")
            return data[3:19]

    async def read(self, name):
        formats = {
            "light": (13, ">IHH", ("Timestamp","Left","Right")),
            "accel": (16, ">Ihhh", ("Timestamp","X","Y","Z")),
            "battery": (14, ">IHB", ("Timestamp","Voltage","Percent")),
            "pose": (1, ">Iiih", ("Timestamp","X","Y","Heading")),
        }
        if self.model != "rt0" or name not in formats:
            raise ValueError(f"{name} is unavailable through the {self.model} adapter")
        dev, fmt, keys = formats[name]
        data = await self.packet(dev, 16 if name == "pose" else 1)
        return dict(zip(keys, struct.unpack_from(fmt, data)))

    async def move(self, mm):
        await self.packet(1, 8, struct.pack(">i", round(mm)))

    async def turn(self, degrees):
        await self.packet(1, 12, struct.pack(">i", round(10*degrees)))

    async def pen(self, down):
        await self.packet(2, 0, bytes([1 if down else 0]))

    async def led(self, red, green, blue):
        await self.packet(3, 2, bytes([1,red,green,blue]), reply=False)

    async def tone(self, hz, ms):
        await self.packet(5, 0, struct.pack(">IH", hz, ms))


class ExampleTransport:
    """Deterministic teaching fixture. No measured physical values."""
    def __init__(self, model):
        self.model = model
        self.samples = 0
        self.start = time.monotonic()

    async def exchange(self, data, prefix, timeout):
        if self.model == "cutebot" and data.startswith(b"W "):
            _, power, duration = map(bytes.decode, data.split())
            times = [0, *range(80,int(duration),80), int(duration)+180]
            self.wall = [f"{'B' if i==0 else 'E' if i==len(times)-1 else 'M'} {t} {round(800-min(t,int(duration))*int(power)/250)}".encode()
                         for i,t in enumerate(times)]
            return f"N {len(times)}".encode()
        if self.model == "cutebot" and data.startswith(b"G "):
            return self.wall[int(data.split()[1])]
        if self.model != "rt0":
            return (self.model if data == b"I\n" else "OK").encode()
        if prefix is None:
            return b""
        dev, cmd, _ = prefix
        stamp = int((time.monotonic()-self.start)*1000)
        payload = b""
        if (dev,cmd) == (0,15):
            payload = b"RT0-example"
        elif (dev,cmd) == (13,1):
            payload = struct.pack(">IHH",stamp,(620,305,240)[self.samples%3],300)
            self.samples += 1
        elif (dev,cmd) == (16,1):
            payload = struct.pack(">Ihhh",stamp,0,0,1000)
        elif (dev,cmd) == (14,1):
            payload = struct.pack(">IHB",stamp,3900,80)
        elif (dev,cmd) == (1,16):
            raise ValueError("Example mode has no measured pose")
        body = prefix + payload.ljust(16,b"\0")
        return body + bytes([crc8(body)])

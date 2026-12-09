"""MicroPython peripheral for Alvik or XRP with aioble installed."""
import asyncio
import bluetooth
import aioble

SERVICE = "a71a5001-c006-4210-a00a-000000000001"


async def serve(model, drive, stop):
    service = aioble.Service(bluetooth.UUID(SERVICE))
    rx = aioble.Characteristic(service, bluetooth.UUID(SERVICE.replace("5001-", "5002-")), write=True, capture=True)
    tx = aioble.Characteristic(service, bluetooth.UUID(SERVICE.replace("5001-", "5003-")), notify=True)
    aioble.register_services(service)
    async def pulse(conn, left, right, ms):
        try:
            drive(left, right)
            await asyncio.sleep_ms(ms)
        finally:
            stop()
        if conn.is_connected():
            tx.notify(conn, b"OK\n")

    stop()
    while True:
        task = None
        try:
            async with await aioble.advertise(250000, name="AT-"+model, services=[bluetooth.UUID(SERVICE)]) as conn:
                while conn.is_connected():
                    try:
                        peer, data = await asyncio.wait_for_ms(rx.written(), 100)
                    except asyncio.TimeoutError:
                        continue
                    if peer != conn:
                        continue
                    parts = data.strip().split()
                    if parts == [b"I"]:
                        tx.notify(conn, model.encode()+b"\n")
                    elif parts == [b"S"]:
                        if task:
                            task.cancel()
                            await asyncio.sleep_ms(0)
                        stop()
                        tx.notify(conn,b"OK\n")
                    elif len(parts)==4 and parts[0]==b"D":
                        try:
                            left,right,ms=map(int,parts[1:])
                            if max(abs(left),abs(right))>100 or not 1<=ms<=2000:
                                raise ValueError()
                            if task:
                                task.cancel()
                                await asyncio.sleep_ms(0)
                            task=asyncio.create_task(pulse(conn,left,right,ms))
                        except ValueError:
                            tx.notify(conn,b"ERR range\n")
                    else:
                        tx.notify(conn,b"ERR command\n")
        finally:
            if task:
                task.cancel()
            stop()
            await asyncio.sleep_ms(0)

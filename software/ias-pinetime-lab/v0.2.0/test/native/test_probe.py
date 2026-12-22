"""Exercise strict exit semantics and synthetic data capture without BLE."""
import asyncio, sys, tempfile, types, json, contextlib, io, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(ROOT/'pi'))
import ble_probe as p
import ias_pinetime as collector
NS=types.SimpleNamespace
class Scanner:
    @staticmethod
    async def find_device_by_address(*args,**kw):return NS(address='mock',name='test')
class Services(list):
    def get_characteristic(self,u):return next(c for s in self for c in s.characteristics if c.uuid==u)
class Client:
    inject=False
    def __init__(self,*args,**kw):
        self.services=Services(NS(uuid=p.normalize(s['uuid']),handle=i,characteristics=[
            NS(uuid=p.normalize(c['uuid']),properties=c['properties'],handle=j,descriptors=[],data=bytes.fromhex(c['initial_hex']))
            for j,c in enumerate(s['characteristics'])]) for i,s in enumerate(p.PROFILE['services']))
    async def __aenter__(self):return self
    async def __aexit__(self,*args):pass
    async def read_gatt_char(self,ch):return ch.data if hasattr(ch,'data') else b'test'
    async def start_notify(self,ch,fn):
        fn(ch,ch.data)
        if self.inject:fn(ch,b'')
    async def stop_notify(self,ch):pass
class Verification(unittest.TestCase):
    def test_mixed_stream_fails(self):
        args=NS(command='inspect',address='mock',seconds=.001,strict=True,require_notifications=True,output=None)
        with patch.dict(sys.modules,{'bleak':NS(BleakScanner=Scanner,BleakClient=Client)}),contextlib.redirect_stdout(io.StringIO()):
            Client.inject=False
            self.assertEqual(asyncio.run(p.main(args)),0)
            Client.inject=True
            self.assertEqual(asyncio.run(p.main(args)),1)
    def test_invalid_motion_recorded(self):
        with tempfile.TemporaryDirectory() as d:
            r=collector.Recorder(Path(d)/'t.db','emulator','mock',motion_period=60)
            for data in [bytes(6),bytes(5),bytes(5),bytes(6)]:r.packet('motion',data,'notify')
            rows=r.db.execute("SELECT source,quality FROM observations ORDER BY id").fetchall()
            self.assertEqual(rows,[('emulator','notification'),('emulator','invalid'),('emulator','invalid')])
            r.close()
if __name__=='__main__':unittest.main()

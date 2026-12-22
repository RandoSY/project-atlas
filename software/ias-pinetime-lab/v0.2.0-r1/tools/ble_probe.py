#!/usr/bin/env python3
"""Independent BLE inventory and telemetry probe for Windows/Linux. Lab-only."""
import argparse, asyncio, collections, datetime, json, pathlib, struct
ROOT=pathlib.Path(__file__).resolve().parents[1]
PROFILE=json.loads((ROOT/'gatt_profile.json').read_text(encoding='utf-8'))
DISTRIBUTION_VERSION='0.2.0-r1'
FIRMWARE_PROTOCOL_VERSION='0.2.0'
BASE='-0000-1000-8000-00805f9b34fb'
def normalize(u):return '0000'+u.lower()+BASE if len(u)==4 else u.lower()
METRICS={'hr':normalize('2a37'),'battery':normalize('2a19'),'steps':'00030001-78fc-48fe-8e23-433b3a1942d0','motion':'00030002-78fc-48fe-8e23-433b3a1942d0'}
def decode(k,p):
    if k=='hr':
        if len(p)<2 or len(p)<(3 if p[0]&1 else 2):raise ValueError('truncated HR')
        bpm=int.from_bytes(p[1:3 if p[0]&1 else 2],'little')
        if not bpm or (p[0]&4 and not p[0]&2):raise ValueError('HR unavailable')
        return bpm
    if k=='battery':
        if len(p)!=1 or p[0]>100:raise ValueError('invalid battery')
        return p[0]
    if k=='steps':return struct.unpack('<I',p)[0]
    if k=='motion':return [x/1024 for x in struct.unpack('<hhh',p)]
    raise ValueError('unknown metric')
def compare(expected,actual):
    def count(chars):
        return collections.Counter((normalize(c['uuid']),tuple(sorted(p for p in c['properties'] if p in ('read','write','write-without-response','notify','indicate')))) for c in chars)
    result=[]
    byid={normalize(x['uuid']):x for x in actual}
    for s in expected:
        key=normalize(s['uuid']); obs=byid.get(key)
        e=count(s['characteristics']); a=count(obs['characteristics']) if obs else collections.Counter()
        result.append({'service':key,'name':s['name'],'match':e==a,'missing':[{'uuid':k[0],'properties':k[1],'count':v} for k,v in (e-a).items()],'extra':[{'uuid':k[0],'properties':k[1],'count':v} for k,v in (a-e).items()]})
    return result
async def main(a):
    try:from bleak import BleakScanner,BleakClient
    except ImportError:raise SystemExit('Install: python -m pip install -r tools/requirements.txt')
    if a.command=='scan':
        for d,adv in (await BleakScanner.discover(timeout=a.seconds,return_adv=True)).values():
            print(f'{d.address:<28} {adv.local_name or d.name or "(unnamed)"}  RSSI={adv.rssi}')
        return 0
    dev=await BleakScanner.find_device_by_address(a.address,timeout=12)
    if not dev:raise SystemExit('Device not discovered; close other BLE clients and retry.')
    counts={k:{'valid':0,'invalid':0,'last_hex':None,'last_value':None,'last_read':None} for k in METRICS}
    started=[]
    async with BleakClient(dev,timeout=15) as client:
        actual=[]
        for s in client.services:
            actual.append({'uuid':s.uuid,'handle':s.handle,'characteristics':[{'uuid':c.uuid,'handle':c.handle,'properties':list(c.properties),'descriptors':[{'uuid':d.uuid,'handle':d.handle} for d in c.descriptors]} for c in s.characteristics]})
        fw={}
        for field,uuid in [('firmware','2a26'),('serial','2a25')]:
            try:fw[field]=bytes(await client.read_gatt_char(normalize(uuid))).decode(errors='replace')
            except Exception:fw[field]=None
        comparison=compare(PROFILE['services'],actual)
        def receive(k,raw):
            c=counts[k];c['last_hex']=bytes(raw).hex(' ')
            try:c['last_value']=decode(k,bytes(raw));c['valid']+=1
            except (ValueError,struct.error):c['invalid']+=1
        for k,u in METRICS.items():
            ch=client.services.get_characteristic(u)
            if ch is None:continue
            if 'read' in ch.properties:
                try:
                    p=bytes(await client.read_gatt_char(ch));counts[k]['last_read']={'hex':p.hex(' '),'value':decode(k,p)}
                except Exception as e:counts[k]['last_read']={'error':str(e)}
            if a.seconds>0 and 'notify' in ch.properties:
                try:
                    await client.start_notify(ch,lambda _,raw,k=k:receive(k,raw));started.append(ch)
                except Exception as e:counts[k]['subscribe_error']=str(e)
        if a.seconds>0:await asyncio.sleep(a.seconds)
        for ch in started:
            try:await client.stop_notify(ch)
            except Exception:pass
    report={'probe_version':FIRMWARE_PROTOCOL_VERSION,'distribution_version':DISTRIBUTION_VERSION,'firmware_protocol_version':FIRMWARE_PROTOCOL_VERSION,'device_info':fw,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'lab_only':True,'reference':PROFILE['reference'],'address':dev.address,'name':dev.name,'services':actual,'comparison':comparison,'telemetry':counts}
    for r in comparison:print(('MATCH' if r['match'] else 'DIFFERENCE'),r['name'])
    print(json.dumps(counts,indent=2))
    if a.output:
        with open(a.output,'x',encoding='utf-8') as f:json.dump(report,f,indent=2)
        print('Saved',a.output)
    if a.strict and any(c['invalid'] or 'subscribe_error' in c for c in counts.values()):return 1
    if a.strict and (not all(r['match'] for r in comparison) or any(not c['last_read'] or 'error' in c['last_read'] for c in counts.values())):return 1
    if a.require_notifications and any(c['valid']==0 for c in counts.values()):return 1
    return 0
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--version',action='version',version=f'IAS probe distribution v{DISTRIBUTION_VERSION} (firmware protocol {FIRMWARE_PROTOCOL_VERSION})');sp=p.add_subparsers(dest='command',required=True)
    sub=sp.add_parser('scan');sub.add_argument('--seconds',type=float,default=8)
    sub=sp.add_parser('inspect');sub.add_argument('--address',required=True);sub.add_argument('--seconds',type=float,default=12);sub.add_argument('--output',type=pathlib.Path);sub.add_argument('--strict',action='store_true');sub.add_argument('--require-notifications',action='store_true')
    a=p.parse_args()
    if not 0<=a.seconds<=3600:p.error('seconds must be 0..3600')
    try:raise SystemExit(asyncio.run(main(a)))
    except KeyboardInterrupt:raise SystemExit(130)

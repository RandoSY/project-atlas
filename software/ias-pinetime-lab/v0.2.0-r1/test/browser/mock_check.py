"""Headless UI integration check, using mock device APIs (no physical BLE/USB).
Requires playwright and locally installed Chromium/Chrome. Standalone test only.
Run from project root: python test/browser/mock_check.py
"""
import functools, json, os, pathlib, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect
ROOT=pathlib.Path(__file__).resolve().parents[2]
profile=json.loads((ROOT/'gatt_profile.json').read_text())
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*_):pass
handler=functools.partial(Quiet,directory=str(ROOT))
server=ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
mock=r"""
(profile=>{
const normalize=u=>u.length===4?'0000'+u+'-0000-1000-8000-00805f9b34fb':u;
const view=h=>new DataView(Uint8Array.from((h.match(/../g)||[]).map(x=>parseInt(x,16))).buffer);
const telemetry={};
class Char extends EventTarget {
  constructor(a){super();this.uuid=normalize(a.uuid);this.properties={};a.properties.forEach(x=>this.properties[x==='write-without-response'?'writeWithoutResponse':x]=true);this.value=view(a.initial_hex);if(a.metric)telemetry[a.metric]=this;}
  async readValue(){const read=this.value;this.dispatchEvent(new Event('characteristicvaluechanged'));return read;}
  async startNotifications(){return this;}
  emit(h){this.value=view(h);this.dispatchEvent(new Event('characteristicvaluechanged'));}
}
const services=profile.services.map(s=>{const chars=s.characteristics.map(c=>new Char(c));return {uuid:normalize(s.uuid),getCharacteristics:async()=>chars};});
const device=new EventTarget();device.name='InfiniTime-IAS-EMU';device.id='mock-not-real';
const gatt={connected:false,async connect(){this.connected=true;return this;},disconnect(){this.connected=false;device.dispatchEvent(new Event('gattserverdisconnected'));},async getPrimaryServices(){return services;}};
device.gatt=gatt;
Object.defineProperty(navigator,'bluetooth',{configurable:true,value:{requestDevice:async()=>device}});
window.mockEmit=(m,h)=>telemetry[m].emit(h);window.mockCommands=[];
const status={firmware:'0.2.0',build:'mock',synthetic:true,reference:'1.16.1',name:device.name,address:'02:00:00:00:00:01',profile:'manual',radio:true,connected:true,subscribed_mask:15,hr:72,battery:85,steps:1000,motion:[0,0,1024],notify_accepted:[0,0,0,0],notify_failed:[0,0,0,0],connections:1,disconnections:0,discarded_writes:0,heap_free:123456,heap_min:120000};
let controller;
const port={async open(){this.readable=new ReadableStream({start(c){controller=c;}});this.writable=new WritableStream({write(b){const cmd=new TextDecoder().decode(b).trim();window.mockCommands.push(cmd);const val=cmd==='status'?'STATUS '+JSON.stringify(status)+'\nOK\n':'OK\n';controller.enqueue(new TextEncoder().encode(val));}});},async close(){}};
Object.defineProperty(navigator,'serial',{configurable:true,value:{requestPort:async()=>port}});
})(PROFILE);
""".replace('PROFILE',json.dumps(profile))
try:
    with sync_playwright() as p:
        executable=os.environ.get('IAS_TEST_CHROME')
        browser=p.chromium.launch(executable_path=executable,headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1366,'height':900},device_scale_factor=1)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.add_init_script(mock)
        page.goto(f'http://127.0.0.1:{server.server_port}/web/')
        expect(page.locator('#bleConnect')).to_be_enabled(timeout=10000)
        page.locator('#bleConnect').click()
        try: expect(page.locator('#bleBadge')).to_have_text('BLE connected')
        except AssertionError:
            print('Connection diagnosis:',page.locator('#message').text_content(),errors)
            raise
        expect(page.locator('#hrValue')).to_have_text('72')
        expect(page.locator('#stepsValue')).to_have_text('1000')
        expect(page.locator('#subscribeCount')).to_have_text('4 / 4')
        assert page.evaluate("valid===4 && stats.hr.count===0 && metrics.hr.lastNotify===0")
        page.evaluate("mockEmit('hr','004B')")
        expect(page.locator('#hrValue')).to_have_text('75')
        page.evaluate("mockEmit('battery','65')")
        expect(page.locator('#invalidCount')).to_have_text('1')
        expect(page.locator('#batteryValue')).to_have_text('85')
        page.locator('#serialConnect').click()
        expect(page.locator('#serialBadge')).to_have_text('USB verified',timeout=10000)
        page.locator('[data-tab=control]').click()
        page.locator('[data-cmd="profile walk"]').click()
        page.wait_for_function("mockCommands.includes('profile walk')")
        page.locator('#hrInput').fill('82')
        page.locator('[data-set=hr]').click()
        page.wait_for_function("mockCommands.includes('set hr 82')")
        page.locator('[data-tab=gatt]').click()
        expect(page.locator('#matchServices')).to_have_text('12 / 12')
        page.locator('[data-tab=trace]').click()
        expect(page.locator('#traceRows')).to_contain_text('INVALID 65')
        page.locator('[data-tab=dashboard]').click()
        page.evaluate("mockEmit('battery','55');mockEmit('steps','e9030000');mockEmit('motion','000000000004');mockEmit('hr','004C');mockEmit('hr','004B')")
        assert page.evaluate('stats.hr.count===3')
        page.locator('#serialDisconnect').click()
        expect(page.locator('#serialBadge')).to_have_text('USB offline')
        page.locator('#bleDisconnect').click()
        expect(page.locator('#bleBadge')).to_have_text('BLE offline')
        assert not errors,errors
        browser.close()
    print('PASS: mock BLE discovery/subscription/read/invalid payload; GATT compare; USB handshake/commands; trace; disconnect; read deduplication')
finally:
    server.shutdown();server.server_close()

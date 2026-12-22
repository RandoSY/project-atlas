"""Run the packaged demonstration, exercising downloads and Chromium read events."""
import functools, os, json, pathlib, tempfile, threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect
root=pathlib.Path(__file__).resolve().parents[2]
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    b=pw.chromium.launch(executable_path=os.getenv('IAS_TEST_CHROME'),headless=True,args=['--no-sandbox'])
    page=b.new_page(viewport={'width':1366,'height':900})
    errors=[]
    page.on('pageerror',lambda e:print('pageerror',e,flush=True) or errors.append(str(e)))
    page.goto(f'http://127.0.0.1:{server.server_port}/web/')
    page.wait_for_function('profile!==null')
    page.click('[data-tab=bench]')
    page.click('#demoBtn')
    expect(page.locator('#runBtn')).to_be_enabled()
    page.click('#runBtn')
    expect(page.locator('#jsonReport')).to_be_enabled(timeout=45000)
    for kind in ('json','html'):
        with page.expect_download() as d:page.click('#'+kind+'Report')
        dest=pathlib.Path(tmp)/('report.'+kind);d.value.save_as(dest)
        content=dest.read_text(encoding='utf8')
        assert 'DEMO' in content
        if os.environ.get('IAS_EXAMPLES'):
            (root/'docs'/('example-DEMO.'+kind)).write_text(content,encoding='utf8')
        if kind=='json':
            r=json.loads(content);print(r['result'],r.get('error'),len(r['tests']),errors)
            assert r['result']=='PASS' and len(r['tests'])==18 and r['firmware']=='0.2.0'
            assert r['distribution_version']=='0.2.0-r1' and r['firmware_protocol_version']=='0.2.0'
        else:assert 'PASS' in content and 'Pause and read' in content and 'Distribution v0.2.0-r1' in content and 'Firmware protocol 0.2.0' in content
    assert not errors, errors
    page.click('#runBtn');page.click('#stopBtn')
    expect(page.locator('#runState')).to_contain_text('STOPPED')
    page.evaluate("sim.pause.add('hr');sim.pause.add('steps');sim.pause.add('battery');sim.pause.add('motion')")
    page.click('[data-tab=trace]');page.click('#clearTrace')
    assert page.evaluate('valid+invalid+trace.length')==0
    page.click('[data-tab=bench]')
    page.evaluate("document.querySelector('#plan').add(new Option('Test clock','12'));document.querySelector('#plan').value='12'")
    page.click('#runBtn')
    expect(page.locator('#runState')).to_contain_text('PASS',timeout=22000)
    assert page.evaluate("report.samples.length>=1 && report.duration_s===12")
    page.evaluate("sim.pause.clear();document.querySelector('#plan').value='0';const old=packet;packet=(k,bad)=>old(k,bad||k==='battery');void 0")
    page.click('#runBtn')
    expect(page.locator('#runState')).to_contain_text('FAIL',timeout=9000)
    assert not errors,errors
    print('PASS downloads, abort, log reset, short endurance, broken-stream failure')
    b.close()
finally:server.shutdown();server.server_close()

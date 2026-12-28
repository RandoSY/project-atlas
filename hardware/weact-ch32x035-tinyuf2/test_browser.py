import os
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME','/usr/bin/chromium'),args=['--single-process','--no-zygote','--disable-gpu','--disable-dev-shm-usage','--disable-software-rasterizer'])
 p=b.new_page()
 p.set_default_timeout(2500)
 p.on('pageerror',lambda e:print(e))
 p.add_init_script("Object.defineProperty(navigator,'serial',{value:{},configurable:true})")
 p.goto(Path('Voltmeter.html').resolve().as_uri())
 p.wait_for_function("document.querySelector('#digits').textContent==='1.650'")
 p.evaluate("""() => Object.defineProperty(navigator,'serial',{value:{requestPort:async()=>({
 open:async()=>{},close:async()=>{},readable:new ReadableStream({start(c){window.send=s=>c.enqueue(new TextEncoder().encode(s))}})
 })}})""")
 p.click('#usb')
 p.evaluate(r"""()=>{send('ATLA');send('S1,0007\r\nATLAS1,4096\n')}""")
 p.wait_for_function("document.querySelector('#digits').textContent==='0.006'")
 p.evaluate(r"""()=>send('ATLAS1,4095\r\n')""")
 p.wait_for_function("document.querySelector('#digits').textContent==='3.299'")
 p.click('#stop')
 p.click('[data-view=wire]')
 assert p.locator('#wire').is_visible()
 p.click('[data-view=setup]')
 assert p.locator('#setup').is_visible()
 print('Browser PASS')
 b.close()

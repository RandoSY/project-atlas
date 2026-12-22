#!/usr/bin/env python3
"""Start the console on loopback; launch installed Chrome on Windows if found."""
import argparse, functools, os, pathlib, shutil, subprocess, sys, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = pathlib.Path(__file__).resolve().parents[1]
class ConsoleFiles(SimpleHTTPRequestHandler):
    def send_head(self):
        path=self.path.split('?',1)[0]
        if path not in {'/web/','/web/index.html','/web/styles.css','/web/app.js','/web/protocol.js','/web/bench.js','/gatt_profile.json'}:
            self.send_error(404)
            return None
        return super().send_head()
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        super().end_headers()

def chrome_path():
    candidates = [shutil.which('chrome'),shutil.which('google-chrome'),shutil.which('chromium')]
    if sys.platform == 'win32':
        for key in ('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA'):
            base=os.environ.get(key)
            if base:candidates.append(str(pathlib.Path(base)/'Google/Chrome/Application/chrome.exe'))
    return next((p for p in candidates if p and pathlib.Path(p).is_file()),None)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=8765);p.add_argument('--no-browser',action='store_true')
    args=p.parse_args()
    if not 1<=args.port<=65535:p.error('port must be 1..65535')
    handler=functools.partial(ConsoleFiles,directory=str(ROOT))
    try: server=ThreadingHTTPServer(('127.0.0.1',args.port),handler)
    except OSError as e: raise SystemExit(f'Cannot bind loopback: {e}. Try --port 8766.')
    url=f'http://127.0.0.1:{args.port}/web/'
    print(f'IAS PineTime Lab v0.2.0-r1 (firmware protocol 0.2.0): {url}\nOpen this address in Google Chrome. Press Ctrl+C to stop.',flush=True)
    if not args.no_browser:
        chrome=chrome_path()
        if chrome:
            try: subprocess.Popen([chrome,url])
            except OSError as e:print(f'Chrome could not launch: {e}')
        else:print('Chrome executable not found; open the printed URL manually.')
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()

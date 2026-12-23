import os,sys,json,subprocess,threading
from pathlib import Path
from datetime import datetime,date
from contextlib import closing
from http.server import ThreadingHTTPServer
import explorer as e
import lab as l
import ias as m

legacy=e.action
DEMO=False
def dispatch(p):
    op=p['op']
    if op=='info':
        info=legacy(p)
        info.update(demo=DEMO,logged=not DEMO and info['logged'])
        return info
    if op in ('login','search','next','check'):
        if DEMO:
            raise RuntimeError('Run ias gui for live Google access.')
        if op=='login':
            p['extras']=['sleep']+p.get('extras',[])
        return legacy(p)
    a,b=[date.fromisoformat(p[k]) for k in ('first','last')]
    if not 0<=(b-a).days<=3660:
        raise RuntimeError('Choose ordered dates within ten years.')
    with closing(l.database(DEMO)) as db:
        if op=='import':
            if DEMO or b>=datetime.now(m.TZ).date():
                raise RuntimeError('Use live mode and completed activity days.')
            l.capture(db,a,b)
        elif op=='note':
            d=date.fromisoformat(p['day'])
            if not a<=d<=b:
                raise ValueError()
            l.journal(db,d,p)
        elif op=='compare':
            return e.compare(db,a,b,date.fromisoformat(p['other']))
        elif op=='hours':
            return list(db.execute('select local,steps,meters,bpm from hourly where day=? order by utc',(str(a),)))
        elif op!='report':
            raise ValueError()
        rows=l.report(db,a,b,True)
        return dict(rows=rows,analysis=l.correlate(rows,p['x'],p['y'],p.get('reverse',False)))
lock=threading.Lock()
def guarded(p):
    # Two browser requests can arrive together. Keep database operations serial.
    with lock:
        return dispatch(p)
e.action=guarded

def run(demo, no_browser=False):
    # The browser is the display. The local Python process owns the database.
    # Bind only to this computer, even on a Pi connected to a home network.
    global DEMO
    DEMO=demo
    os.umask(0o077)
    m.BASE.mkdir(exist_ok=True)
    if DEMO:
        with closing(l.database(True)) as db:
            l.seed(db)
    e.SITE='127.0.0.1:'+('8767' if DEMO else '8766')
    with ThreadingHTTPServer(('127.0.0.1',int(e.SITE.split(':')[1])),e.Handler) as server:
        url='http://'+e.SITE+'/#'+e.KEY
        print('IAS Sleep Lab. Press Ctrl+C to stop. Private link:',url,flush=True)
        if not no_browser:
            chrome = m.find_chrome()
            if not chrome:
                raise RuntimeError('Google Chrome not found. Install Chrome or run with --no-browser.')
            subprocess.Popen([chrome, '--app=' + url])
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

"""Single-user, loopback-only IAS search console."""
import json, os, secrets, sys, sqlite3, webbrowser, io
from http.server import BaseHTTPRequestHandler, HTTPServer
from contextlib import redirect_stdout
from pathlib import Path
from datetime import date,datetime
import ias as m

HERE=Path(__file__).resolve().parent
CAT=json.loads((HERE/'metrics.json').read_text())
EXTRA={'sleep','ecg','irn','nutrition','mindfulness'}
SITE='127.0.0.1:8764'
KEY=secrets.token_urlsafe(32)
TUNNEL='--tunnel' in sys.argv
ARCH=m.BASE/'archive'
ROLL={'floors','total-calories','calories-in-heart-rate-zone'}

def pages(api,metric,first,last,family):
    kind,scope,version=CAT[metric]
    url=f'https://health.googleapis.com/{version}/users/me/dataTypes/{metric}/dataPoints'
    if family not in (m.WEAR,m.ALL):
        raise ValueError()
    if metric in ROLL:
        while first<=last:
            stop=min(last+ m.DAY,first+13*m.DAY)
            body={'range':{'startTime':m.stamp(m.midnight(first)),'endTime':m.stamp(m.midnight(stop))},
                  'windowSize':'3600s','dataSourceFamily':family}
            yield from fetch(api,url+':rollUp',body,True)
            first=stop
        return
    params={'pageSize':25 if kind=='Session' else 250}
    if metric=='sleep' or kind=='Food':
        if family!=m.ALL:
            raise RuntimeError("Choose All sources. This collection cannot filter by device.")
    else:
        params['dataSourceFamily']=family
    if kind!='Food':
        field=metric.replace('-','_')
        a,b=str(first),str(last+m.DAY)
        if kind=='Daily':
            field+='.date'
        elif metric=='sleep':
            field+='.interval.civil_end_time'
        elif kind=='Session' and metric!='electrocardiogram':
            field+='.interval.civil_start_time'
        else:
            field+='.sample_time.physical_time' if kind=='Sample' else '.interval.start_time'
            a,b=m.stamp(m.midnight(first)),m.stamp(m.midnight(last+m.DAY))
        params['filter']=f'{field} >= "{a}"'
        if metric!='electrocardiogram':
            params['filter']+=f' AND {field} < "{b}"'
    yield from fetch(api,url,params,False)

def fetch(api,url,params,post):
    seen=set()
    while True:
        method=api.post if post else api.get
        r=method(url,timeout=60,allow_redirects=False,**{('json' if post else 'params'):params.copy()})
        if r.status_code!=200:
            raise RuntimeError(f"HTTP {r.status_code}. Check scopes, filters and troubleshooting in START-HERE.")
        obj=r.json()
        field='rollupDataPoints' if post else 'dataPoints'
        if field not in obj and set(obj)-{'nextPageToken'}:
            raise RuntimeError('Unrecognized API response.')
        yield obj.get(field,[])
        token=obj.get('nextPageToken')
        if not token:
            return
        if token in seen:
            raise RuntimeError('Repeated page token.')
        seen.add(token)
        params['pageToken']=token

def compare(db,first,last,other):
    def summarize(day):
        end=day+(last-first)
        records=db.execute("""SELECT day, sum(steps),count(steps), count(bpm),count(*),
           avg(case when steps>=1 then bpm end),sum(case when steps>=1 and bpm is not null then 1 else 0 end)
           FROM hourly WHERE day BETWEEN ? AND ? GROUP BY day""",(str(day),str(end))).fetchall()
        def mean(i):
            v=[r[i] for r in records if r[i]!=None]
            return round(sum(v)/len(v),1) if v else None
        return dict(start=str(day),end=str(end),requested_days=(end-day).days+1,
            days_with_steps=sum(r[1] is not None for r in records),reported_step_hours=sum(r[2] for r in records),
            reported_hr_hours=sum(r[3] for r in records),possible_hours=int((m.midnight(end+m.DAY)-m.midnight(day))/m.HOUR),
            mean_steps_per_reporting_day=mean(1),paired_hours=sum(r[6] for r in records),
            mean_of_daily_bpm_in_hours_with_steps=mean(5))
    return [summarize(first),summarize(other)]

stream=None
def action(p):
    global stream
    op=p['op']
    if op=='info':
        return dict(metrics=CAT,logged=(m.BASE/'token.json').exists(),today=str(datetime.now(m.TZ).date()),
                    yesterday=str(datetime.now(m.TZ).date()-m.DAY),tunnel=TUNNEL)
    if op=='login':
        scopes=m.SCOPES+['https://www.googleapis.com/auth/googlehealth.'+s+'.readonly' for s in sorted(EXTRA.intersection(p['extras']))]
        stream=None
        if not (m.BASE/'client.json').exists():
            raise RuntimeError("Save the Desktop OAuth file as IAS-Health/client.json in your home folder first.")
        m.login(m.BASE/'client.json',TUNNEL,scopes)
        return {'message':'Google login complete. Run Check sources.'}
    if op=='next':
        if stream is None:
            raise RuntimeError('Start a new search.')
        try:
            return dict(rows=next(stream),done=False)
        except StopIteration:
            stream=None
            return dict(rows=[],done=True)
        except Exception:
            stream=None
            raise
    first,last=date.fromisoformat(p['first']),date.fromisoformat(p['last'])
    if first>last:
        raise RuntimeError('Choose ordered dates.')
    if op=='search':
        stream=pages(m.connect(),p['metric'],first,last,m.WEAR if p['wear'] else m.ALL)
        return action({'op':'next'})
    if op=='check':
        buf=io.StringIO()
        with redirect_stdout(buf):
            try:
                m.check(m.connect(),first)
            except RuntimeError as exc:
                print(exc)
        return dict(message=buf.getvalue())
    with sqlite3.connect(ARCH/'ias.sqlite3') as db:
        db.execute(m.SCHEMA)
        if op=='archive':
            if last>=datetime.now(m.TZ).date():
                raise RuntimeError('Only completed local days may be archived.')
            m.sync(db,m.connect(),first,last)
            m.export(db,ARCH)
            return dict(message='Archive updated. Open dashboard to review coverage.')
        if op=='compare':
            return dict(comparison=compare(db,first,last,date.fromisoformat(p['other'])))
        if op=='local':
            return dict(local=[dict(zip(('utc','local','day','steps','meters','bpm','source'),row)) for row in
                db.execute('SELECT * FROM hourly WHERE day BETWEEN ? AND ? ORDER BY utc',(str(first),str(last)))])
    raise ValueError()

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def send(self,value,mime='application/json'):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(value.encode())
    def do_GET(self):
        if self.headers.get('Host')!=SITE or self.path!='/':
            return self.send_error(404)
        self.send((HERE/'console.tpl').read_text(encoding='utf8'),'text/html')
    def do_POST(self):
        if (self.path!='/api' or self.headers.get('Host')!=SITE or self.headers.get('Origin')!='http://'+SITE
            or self.headers.get('X-IAS')!=KEY):
            return self.send_error(403)
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<8192:
                raise ValueError()
            payload=json.loads(self.rfile.read(size))
            if payload['op']=='dashboard':
                file=ARCH/'dashboard.html'
                if not file.exists():
                    raise RuntimeError('Archive a date first.')
                return self.send(json.dumps({'html':file.read_text(encoding='utf8')}))
            result=action(payload)
        except Exception as exc:
            result={'error':str(exc) if type(exc) is RuntimeError else type(exc).__name__+' — see START-HERE.html'}
        self.send(json.dumps(result))

if __name__=='__main__':
    os.umask(0o077)
    ARCH.mkdir(mode=0o700,parents=True,exist_ok=True)
    with HTTPServer(('127.0.0.1',8764),Handler) as server:
        link='http://'+SITE+'/#'+KEY
        print('Private local console. Ctrl+C to stop.',link,flush=True)
        if not TUNNEL:
            webbrowser.open(link)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

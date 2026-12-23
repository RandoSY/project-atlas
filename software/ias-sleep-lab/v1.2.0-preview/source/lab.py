"""IAS sleep laboratory. Local calendar days refer to Indianapolis."""
import json, random, sqlite3, statistics as stats, math, os, sys
from datetime import date,datetime,timedelta
from pathlib import Path
import ias as m
from explorer import pages

DAY=m.DAY
REAL=m.BASE/'archive'/'ias.sqlite3'
DEMO=m.BASE/'lab-demo'/'synthetic.sqlite3'
X=['steps','evening','exercise','late_exercise','day_bpm','caffeine','nap']
Y=['awake','awakenings','asleep','rested']
def database(demo=False,readonly=False):
    path=DEMO if demo else REAL
    if readonly:
        db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
        db.execute('PRAGMA query_only=ON')
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        db=sqlite3.connect(path)
        if not demo and db.execute("select name from sqlite_master where name='hourly'").fetchone() and not db.execute("select name from sqlite_master where name='lab_days'").fetchone():
            backup=path.parent/('pre-lab-'+datetime.now().strftime('%Y%m%d-%H%M%S%f')+'.sqlite3')
            with sqlite3.connect(backup) as out:
                db.backup(out)
            out.close()
        db.execute(m.SCHEMA)
        db.execute('CREATE TABLE IF NOT EXISTS lab_days(day TEXT PRIMARY KEY,payload TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS journal(day TEXT PRIMARY KEY,payload TEXT)')
        db.commit()
    return db

def days(a,b):
    for i in range((b-a).days+1):
        yield a+i*DAY

def clock(s):
    return m.instant(s).astimezone(m.TZ)

def metrics(day,sleeps,workouts):
    wake=day+DAY
    nights=[s for s in sleeps if clock(s['interval']['endTime']).date()==wake and s.get('metadata',{}).get('mainSleep')]
    r=dict(wake=str(wake),sleep_status='missing' if not nights else 'multiple main records',exercise=0,late_exercise=0)
    if len(nights)==1:
        s=nights[0]
        start=clock(s['interval']['startTime'])
        end=clock(s['interval']['endTime'])
        r.update(bed=start.isoformat(),end=end.isoformat(),sleep_status='ok' if
                 day<=start.date()<=wake and start>=m.midnight(wake)-4*m.HOUR
                 and start<end and end.hour<15 else 'outside night window')
        summary=s.get('summary',{})
        for field,src in [('asleep','minutesAsleep'),('awake','minutesAwake')]:
            if src in summary:
                r[field]=int(summary[src])
        for stage in summary.get('stagesSummary',[]):
            if stage.get('type')=='AWAKE' and 'count' in stage:
                r['awakenings']=int(stage['count'])
    # Union of logged workout intervals prevents overlapping logs from double counting.
    spans=[]
    for w in workouts:
        a,b=(m.instant(w['interval'][k]) for k in ('startTime','endTime'))
        if a<b:
            spans.append((a,b))
    for key,h in [('exercise',6),('late_exercise',17)]:
        cursor=m.midnight(wake)-(24-h)*m.HOUR
        stop=m.midnight(wake)-4*m.HOUR
        for a,b in sorted(spans):
            lo,hi=max(cursor,a),min(stop,b)
            if hi>lo:
                r[key]+=(hi-lo).total_seconds()/60
                cursor=hi
        r[key]=round(r[key],1)
    return r

def capture(db,a,b):
    api=m.connect()
    for offset in range(0,(b-a).days+1,13):
        first=a+offset*DAY
        last=min(b,first+12*DAY)
        hours=m.collect(api,first,last)
        def records(name,start,end,key,family):
            return [p[key] for page in pages(api,name,start,end,family) for p in page]
        sleeps=records('sleep',first+DAY,last+DAY,'sleep',m.ALL)
        workouts=records('exercise',first-DAY,last,'exercise',m.WEAR)
        data=[(str(d),metrics(d,sleeps,workouts)) for d in days(first,last)]
        if not sleeps and not any(any(x is not None for x in row[3:6]) for row in hours):
            raise RuntimeError('No readings in this chunk. Check account and dates.')
        with db:
            for d,r in data:
                old=db.execute('select payload from lab_days where day=?',(d,)).fetchone()
                if old and any(k in json.loads(old[0]) and k not in r for k in ['awake','asleep','awakenings']):
                    raise RuntimeError('Missing previously saved sleep on re-read. Chunk rolled back.')
                db.execute('replace into lab_days values (?,?)',(d,json.dumps(r)))
            m.write_rows(db,hours)

def journal(db,d,p):
    data={'note':str(p.get('note',''))[:300]}
    for k,lo,hi in [('nap',0,1440),('caffeine',0,1),('rested',1,5)]:
        if p.get(k) not in (None,''):
            value=int(p[k])
            if not lo<=value<=hi:
                raise ValueError()
            data[k]=value
    with db:
        db.execute('replace into journal values (?,?)',(str(d),json.dumps(data)))

def report(db,first,last,notes=False):
    if first>last or (last-first).days>3660:
        raise ValueError('Choose up to ten years')
    rows={str(d):dict(day=str(d),wake=str(d+DAY),sleep_status='not captured',step_hours=0,hr_hours=0) for d in days(first,last)}
    for table in ['lab_days','journal']:
        for day,p in db.execute('select day,payload from '+table+' where day between ? and ?', (str(first),str(last))):
            obj=json.loads(p)
            if not notes:
                obj.pop('note',None)
            rows[day].update(obj)
    for d,n,s,l,e,h,b in db.execute("""select day,count(steps),sum(steps),
        count(case when substr(local,12,2)>='17' then steps end),
        sum(case when substr(local,12,2)>='17' then steps end),count(bpm),round(avg(bpm),1)
        from hourly where day between ? and ? and substr(local,12,2)>='06' and substr(local,12,2)<'20' group by day""",(str(first),str(last))):
        rows[d].update(step_hours=n,steps=s,evening=e if l==3 else None,hr_hours=h,day_bpm=b)
    return list(rows.values())

def rank(v):
    from collections import Counter
    ranks={}
    i=0
    for x,n in sorted(Counter(v).items()):
        ranks[x]=i+(n+1)/2
        i+=n
    return [ranks[x] for x in v]

def correlate(rows,x,y,reverse=False):
    """The common calculation for all three interfaces.

    Each row joins one activity date to the sleep ending the following day.
    In reverse mode we pair activity with the preceding night instead.
    A missing hour is unknown, not evidence of zero activity.
    """
    if x not in X or y not in Y:
        raise ValueError()
    points=[]
    for i,r in enumerate(rows):
        if reverse and not i:
            continue
        night=rows[i-int(reverse)]
        if night.get('sleep_status')!='ok' or r.get(x) is None or night.get(y) is None:
            continue
        if x=='steps' and r['step_hours']<14 or x=='day_bpm' and r['hr_hours']<14:
            continue
        if reverse and clock(night["end"]).time().isoformat()>"06:00:00":
            continue
        points.append([r['day'],r[x],night[y]])
    # Spearman's rho is Pearson correlation applied to ranks. Ties get
    # their mean position. A constant series has no defined correlation.
    a,b=([p[i] for p in points] for i in [1,2])
    rho=None
    reason='Need 14 pairs' if len(points)<14 else 'No variation'
    if len(points)>=14 and len(set(a))>1 and len(set(b))>1:
        rho=round(stats.correlation(rank(a),rank(b)),3)
        reason='Exploratory association only'
    return dict(x=x,y=y,n=len(points),excluded=len(rows)-len(points),rho=rho,reason=reason,points=points)

def seed(db):
    if db.execute('select count(*) from lab_days').fetchone()[0]:
        return
    # A fixed seed makes this a repeatable bench test on both computers.
    rng=random.Random(815)
    a=date(2026,9,1)
    for i,d in enumerate(days(a,a+59*DAY)):
        n=rng.randrange(120,480)
        t=m.midnight(d)
        hours=[]
        while t<m.midnight(d+DAY):
            loc=t.astimezone(m.TZ)
            steps=rng.randrange(n) if 6<=loc.hour<20 else 0
            if i%15==0 and loc.hour==12:
                steps=None
            hours.append((m.stamp(t),loc.isoformat(),str(d),steps,None,65+int((steps or 0)/15),'SIMULATED'))
            t+=m.HOUR
        m.write_rows(db,hours)
        awake=105-n//5+rng.randint(0,20)
        r=dict(wake=str(d+DAY),bed=(m.midnight(d+DAY)-m.HOUR).isoformat(),end=(m.midnight(d+DAY)+6*m.HOUR).isoformat(),
               awake=awake,asleep=420-awake,awakenings=awake//9,exercise=n//9,late_exercise=0,
               sleep_status='ok')
        db.execute('replace into lab_days values (?,?)',(str(d),json.dumps(r)))
    db.commit()

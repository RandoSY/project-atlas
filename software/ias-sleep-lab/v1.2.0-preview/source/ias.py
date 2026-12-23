"""IAS Google Health Importer 1.0.0. One wearer per archive."""
import argparse, csv, json, os, shutil, sqlite3, sys, time, tempfile, webbrowser
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path.home() / "IAS-Health"
SCOPES = ["https://www.googleapis.com/auth/googlehealth." + x + ".readonly"
          for x in ("activity_and_fitness", "health_metrics_and_measurements")]
WEAR = "users/me/dataSourceFamilies/google-wearables"
ALL = "users/me/dataSourceFamilies/all-sources"
URL = "https://health.googleapis.com/v4/users/me/dataTypes/{}/dataPoints:rollUp"
DAY, HOUR = timedelta(days=1), timedelta(hours=1)
UTC = timezone.utc
TZ = ZoneInfo("America/Indiana/Indianapolis")
FIELDS = {"steps": ("steps","countSum"), "distance": ("distance","millimetersSum"),
          "heart-rate": ("heartRate","beatsPerMinuteAvg")}

def save(path, data):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
        f.write(data)
    os.replace(f.name, path)

def find_chrome():
    if os.name == "nt":
        for env in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            base = os.getenv(env)
            if base:
                p = Path(base) / "Google" / "Chrome" / "Application" / "chrome.exe"
                if p.exists():
                    return str(p)
    for name in ("chrome", "google-chrome", "chromium-browser", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    return None

def api_error(response, context=""):
    detail = ""
    try:
        err = response.json()
        if isinstance(err, dict):
            obj = err.get("error")
            if isinstance(obj, dict):
                status = obj.get("status", "")
                msg = obj.get("message", "")
                parts = [str(p).strip() for p in (status, msg) if p]
                detail = " - ".join(parts)
            elif obj:
                detail = str(obj)
    except Exception:
        detail = ""
    if detail:
        detail = " ".join(detail.splitlines())[:240]
        return f"HTTP {response.status_code}{context}: {detail}"
    return f"HTTP {response.status_code}{context}. See troubleshooting in START-HERE.html."

def login(client, tunnel, scopes=None):
    scopes = scopes or SCOPES
    from google_auth_oauthlib.flow import InstalledAppFlow
    raw = json.loads(Path(client).read_text(encoding="utf-8-sig"))
    if not isinstance(raw, dict) or "installed" not in raw:
        if isinstance(raw, dict) and "web" in raw:
            raise RuntimeError("client.json is a Web application client. Create a Desktop app OAuth client in Google Cloud Console and save it as IAS-Health/client.json.")
        raise RuntimeError("Invalid client.json format. Download a Desktop app OAuth client JSON from Google Cloud Console.")
    config = raw["installed"]
    flow = InstalledAppFlow.from_client_config({"installed":{
        "client_id":config["client_id"], "client_secret":config["client_secret"],
        "auth_uri":"https://accounts.google.com/o/oauth2/auth",
        "token_uri":"https://oauth2.googleapis.com/token"}}, scopes, autogenerate_code_verifier=True)
    run_kwargs = dict(host="127.0.0.1", port=8765 if tunnel else 0,
        open_browser=not tunnel, timeout_seconds=300, prompt="consent select_account",
        access_type="offline", success_message="Return to the IAS terminal to confirm authorization.")
    if not tunnel:
        chrome = find_chrome()
        if not chrome:
            raise RuntimeError("Google Chrome not found. Install Chrome or run with --tunnel.")
        webbrowser.register("ias-chrome", None, webbrowser.BackgroundBrowser(chrome), preferred=True)
        run_kwargs["browser"] = "ias-chrome"
    try:
        cred = flow.run_local_server(**run_kwargs)
    except Warning:
        raise RuntimeError("Incomplete consent (some permissions were not granted). Check all requested read permissions on the Google screen and retry login.")
    if not cred.refresh_token or not set(scopes).issubset(cred.granted_scopes or cred.scopes or []):
        raise RuntimeError("Incomplete consent. Check all requested read permissions and retry login.")
    BASE.mkdir(parents=True, exist_ok=True)
    save(BASE/"token.json", cred.to_json())
    print("Authorization saved locally. Run check next.")

def connect():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import AuthorizedSession, Request
    token = BASE/"token.json"
    if not token.exists():
        raise RuntimeError("Run login first.")
    creds = Credentials.from_authorized_user_file(str(token))
    if not creds.valid:
        try:
            creds.refresh(Request())
        except Exception:
            raise RuntimeError("Saved Google authorization expired or was revoked. Click Sign in with Google again.")
        save(token, creds.to_json())
    return AuthorizedSession(creds)

def midnight(day):
    return datetime.combine(day,datetime.min.time(),tzinfo=TZ).astimezone(UTC)

def stamp(t):
    return t.astimezone(UTC).isoformat().replace("+00:00","Z")

def instant(s):
    t = datetime.fromisoformat(s.replace("Z","+00:00"))
    if not t.tzinfo:
        raise ValueError("Missing UTC offset")
    return t.astimezone(UTC)

def query(session, metric, start, end, family=WEAR):
    body = {"range":{"startTime":stamp(start),"endTime":stamp(end)},
            "windowSize":"3600s","dataSourceFamily":family,"pageSize":1440}
    seen, result = set(), {}
    key, field = FIELDS[metric]
    while True:
        for attempt in range(5):
            response = session.post(URL.format(metric),json=body.copy(),timeout=45,allow_redirects=False)
            if response.status_code not in (429,500,502,503,504) or attempt==4:
                break
            time.sleep(2**attempt)
        if response.status_code != 200:
            raise RuntimeError(api_error(response, f" for {metric}"))
        obj = response.json()
        if not isinstance(obj,dict) or set(obj)-{"rollupDataPoints","nextPageToken"}:
            raise ValueError("Unexpected rollup envelope")
        for row in obj.get("rollupDataPoints",[]):
            t = instant(row["startTime"])
            if (not start <= t < end or (t-start)%HOUR or instant(row["endTime"])!=t+HOUR or t in result):
                raise ValueError("Duplicate or misaligned time bucket")
            payload = row.get(key)
            if payload is None:
                if set(row)-{"startTime","endTime"}:
                    raise ValueError("Unknown metric")
                continue
            if not payload:
                continue
            v = float(payload[field]) if metric=="heart-rate" else int(payload[field])
            if v<0 or (metric=="heart-rate" and not 0<v<=300):
                raise ValueError("Invalid measurement")
            result[t] = v/1000 if metric=="distance" else v
        token = obj.get("nextPageToken")
        if not token:
            return result
        if token in seen:
            raise ValueError("Repeated page token")
        seen.add(token)
        body["pageToken"] = token

def collect(session, first, last):
    start, end = midnight(first), midnight(last+DAY)
    data = [query(session,m,start,end) for m in FIELDS]
    rows = []
    while start < end:
        local = start.astimezone(TZ)
        rows.append((stamp(start),local.isoformat(),local.date().isoformat(),
                     *(v.get(start) for v in data),WEAR))
        start += HOUR
    return rows

SCHEMA = """CREATE TABLE IF NOT EXISTS hourly(
 utc TEXT PRIMARY KEY, local TEXT, day TEXT, steps INTEGER, meters REAL,
 bpm REAL, source TEXT)"""
SUMMARY = """SELECT day, sum(steps) steps, round(sum(meters),2) meters,
 round(avg(bpm),1) mean_of_hourly_bpm, count(steps) step_hours,
 count(meters) distance_hours, count(bpm) hr_hours, count(*) hours
 FROM hourly GROUP BY day ORDER BY day"""

def write_rows(db, rows):
    with db:
        for row in rows:
            old = db.execute("SELECT steps, meters, bpm FROM hourly WHERE utc=?",row[:1]).fetchone()
            if old and any(x is not None and y is None for x,y in zip(old,row[3:6])):
                raise RuntimeError("Re-read lost existing values on "+row[2]+". Chunk rolled back. Check sync before retry.")
        db.executemany("INSERT OR REPLACE INTO hourly VALUES(?,?,?,?,?,?,?)",rows)

def show(label, data):
    print(label, sum(data) if data else "MISSING", "from",len(data),"reported hours")

def check(session, day):
    rows = collect(session,day,day)
    mixed = query(session,"steps",midnight(day),midnight(day+DAY),ALL)
    print(day,"Indianapolis time | No records saved")
    steps, distance, hr = [[r[i] for r in rows if r[i] is not None] for i in (3,4,5)]
    show("Wearable steps:", steps)
    show("All-source steps:", list(mixed.values()))
    show("Wearable meters:",distance)
    print("Hours with wearable heart rate:",len(hr),"/",len(rows))
    if not steps or not hr:
        raise RuntimeError("Incomplete check. Verify Fitbit sync, date, account and consent.")
    print("Read succeeded. Compare wearable total with the watch before backfill.")

def export(db, directory, demo=False):
    import io
    for name,sql in [("hourly","SELECT * FROM hourly ORDER BY utc"),("daily",SUMMARY)]:
        cur = db.execute(sql)
        cols = [c[0] for c in cur.description]
        rows = [dict(zip(cols,r)) for r in cur]
        buf = io.StringIO(newline="")
        writer = csv.DictWriter(buf,fieldnames=cols)
        writer.writeheader()
        writer.writerows(rows)
        save(directory/(name+".csv"),buf.getvalue())
        save(directory/(name+".json"),json.dumps(rows,allow_nan=False))
        if name=="hourly":
            hourly = rows
    if rows:
        template = Path(__file__).with_name("dashboard.tpl").read_text(encoding="utf8")
        save(directory/"dashboard.html",template.replace("@TITLE@", "SIMULATED" if demo else "Google wearables")
             .replace("@DAILY@",json.dumps(rows)).replace("@HOURLY@",json.dumps(hourly)))
        print("Report:",directory/"dashboard.html")
    else:
        print("No archived dates.")

def sync(db, session, first, last):
    while first<=last:
        stop = min(first+12*DAY,last)
        rows = collect(session,first,stop)
        if not any(r[3] is not None or r[4] is not None or r[5] is not None for r in rows):
            raise RuntimeError(f"No data {first} through {stop}. Nothing committed for chunk. Check date or skip gap.")
        write_rows(db,rows)
        print("Saved",first,"through",stop,"| hours with steps, distance, HR:",
              *(sum(r[i] is not None for r in rows) for i in (3,4,5)))
        first = stop+DAY

def demo(directory):
    db = sqlite3.connect(":memory:")
    db.execute(SCHEMA)
    rows=[]
    for i in range(72):
        t = midnight(date(2026,12,18))+i*HOUR
        h = i%24
        steps = (i*61)%430 if 7<=h<21 else 0
        rows.append((stamp(t),t.astimezone(TZ).isoformat(),str(t.astimezone(TZ).date()),
                     None if i==35 else steps,None if i==35 else steps*.61,
                     None if i in (36,37) else round(64+steps*.08,1),"SIMULATED"))
    write_rows(db,rows)
    export(db,directory,True)

def main():
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    auth=sub.add_parser("login")
    auth.add_argument("client")
    auth.add_argument("--tunnel",action="store_true")
    yesterday=datetime.now(TZ).date()-DAY
    sub.add_parser("check").add_argument("day",nargs="?",type=date.fromisoformat,default=yesterday)
    b=sub.add_parser("backfill")
    for arg in ("first","last"):
        b.add_argument(arg,type=date.fromisoformat)
    for name in ("demo","sync","export"):
        sub.add_parser(name)
    a=p.parse_args()
    directory=BASE/("demo" if a.action=="demo" else "archive")
    directory.mkdir(parents=True,exist_ok=True,mode=0o700)
    if a.action=="demo":
        return demo(directory)
    if a.action=="login":
        return login(a.client,a.tunnel)
    if a.action=="check":
        return check(connect(),a.day)
    db=sqlite3.connect(directory/"ias.sqlite3")
    db.execute(SCHEMA)
    if a.action!="export":
        if a.action=="sync":
            recent=db.execute("SELECT max(day) FROM hourly").fetchone()[0]
            first=min(yesterday,date.fromisoformat(recent))-2*DAY if recent else yesterday-2*DAY
            last=yesterday
        else:
            first,last=a.first,a.last
        if not first<=last<=yesterday:
            raise RuntimeError("Use ordered, completed dates through yesterday.")
        sync(db,connect(),first,last)
    export(db,directory)

if __name__=="__main__":
    try:
        main()
    except Exception as exc:
        print("IAS stopped:",str(exc) if type(exc) is RuntimeError else type(exc).__name__,
              "| See START-HERE.html. Private error details suppressed.",file=sys.stderr)
        sys.exit(1)

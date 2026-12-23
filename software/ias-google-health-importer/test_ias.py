import unittest, tempfile, json, sqlite3, io
from unittest.mock import patch, Mock
from contextlib import redirect_stdout
from pathlib import Path
from datetime import date
import ias as m

D=date(2026,12,22)
T=m.midnight(D)

class Fake:
    def __init__(self):
        self.calls=[]
    def post(self,url,json,**kwargs):
        self.calls.append((url,json))
        metric=url.split('/')[-2]
        key,field=m.FIELDS[metric]
        value={"steps":"120","distance":"72000","heart-rate":74.5}[metric]
        if json["dataSourceFamily"]==m.ALL:
            value="2500"
        t=m.instant(json['range']['startTime'])
        if 'pageToken' in json:
            t+=m.HOUR
        data={'rollupDataPoints':[dict(startTime=m.stamp(t),endTime=m.stamp(t+m.HOUR),
                                       **{key:{field:value}})]}
        if metric=='steps' and 'pageToken' not in json:
            data["nextPageToken"]="test"
        return Mock(status_code=200,json=lambda:data)

class TestIAS(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.execute(m.SCHEMA)
        self.api=Fake()
    def tearDown(self):
        self.db.close()
    def test_pagination_and_units(self):
        rows=m.collect(self.api,D,D)
        self.assertEqual(rows[0][3:6],(120,72.0,74.5))
        self.assertEqual(rows[1][3],120)
        self.assertIsNone(rows[2][3])
        self.assertTrue(all(c[1]['dataSourceFamily']=='users/me/dataSourceFamilies/google-wearables' for c in self.api.calls))
        self.assertEqual(self.api.calls[0][1]['range']['startTime'],'2026-12-22T05:00:00Z')
    def test_compare_only(self):
        with redirect_stdout(io.StringIO()) as out:
            m.check(self.api,D)
        self.assertIn("All-source steps: 5000",out.getvalue())
        self.assertIn("Wearable steps: 240",out.getvalue())
    def test_dst(self):
        for d,n in [(date(2026,3,8),23),(date(2026,11,1),25)]:
            rows=m.collect(self.api,d,d)
            self.assertEqual(len(set(r[1] for r in rows)),n)
    def test_replay_and_export(self):
        rows=m.collect(self.api,D,D)
        for _ in range(2):
            m.write_rows(self.db,rows)
        self.assertEqual(self.db.execute(m.SUMMARY).fetchone()[1:],(240,72.0,74.5,2,1,1,24))
        with tempfile.TemporaryDirectory() as td,redirect_stdout(io.StringIO()):
            m.export(self.db,Path(td))
            self.assertEqual(len(json.loads((Path(td)/'hourly.json').read_text())),24)
            self.assertTrue((Path(td)/"daily.csv").exists())
    def test_guard(self):
        rows=m.collect(self.api,D,D)
        m.write_rows(self.db,rows)
        with self.assertRaises(RuntimeError):
            m.write_rows(self.db,[rows[0][:3]+(None,72.0,74.5,m.WEAR)])
        self.assertEqual(self.db.execute(m.SUMMARY).fetchone()[1],240)
    def test_error(self):
        api=Mock()
        api.post.return_value.status_code=403
        with self.assertRaisesRegex(RuntimeError,'HTTP 403'):
            m.sync(self.db,api,D,D)
        self.assertEqual(self.db.execute('select count(*) from hourly').fetchone()[0],0)
    def test_zero_and_absent(self):
        api=Mock()
        api.post.return_value.status_code=200
        api.post.return_value.json.side_effect=[{},{"rollupDataPoints":[{"startTime":m.stamp(T),"endTime":m.stamp(T+m.HOUR),"steps":{"countSum":"0"}}]}]
        self.assertEqual(m.query(api,'steps',T,T+m.HOUR),{})
        self.assertEqual(m.query(api,'steps',T,T+m.HOUR),{T:0})
    def test_chunks(self):
        with redirect_stdout(io.StringIO()):
            m.sync(self.db,self.api,D-30*m.DAY,D)
        self.assertEqual(len(self.api.calls),12)
        self.assertEqual(len(self.db.execute(m.SUMMARY).fetchall()),31)
    def test_login_offline(self):
        with tempfile.TemporaryDirectory() as td,patch.object(m,'BASE',Path(td)),patch('google_auth_oauthlib.flow.InstalledAppFlow.run_local_server') as server,redirect_stdout(io.StringIO()):
            f=Path(td)/"client.json"
            f.write_text(json.dumps({"installed":{"client_id":"dummy","client_secret":"dummy"}}))
            server.return_value.granted_scopes=m.SCOPES
            server.return_value.to_json.return_value="{}"
            m.login(f,True)
            self.assertEqual(server.call_args.kwargs['port'],8765)
            self.assertTrue(all(s.endswith('.readonly') for s in m.SCOPES))
            self.assertTrue((Path(td)/"token.json").exists())

class ExplorerTests(unittest.TestCase):
    def test_catalog(self):
        import explorer as e
        api=Mock()
        api.get.return_value.status_code=api.post.return_value.status_code=200
        api.get.return_value.json.return_value=api.post.return_value.json.return_value={}
        for metric in e.CAT:
            self.assertEqual(list(e.pages(api,metric,D,D,m.ALL)),[[]])
        self.assertEqual(len(e.CAT),46)
        list(e.pages(api,'sleep',D,D,m.ALL))
        self.assertIn("civil_end_time",api.get.call_args.kwargs['params']['filter'])
        self.assertNotIn("dataSourceFamily",api.get.call_args.kwargs['params'])
    def test_comparison(self):
        import explorer as e
        db=sqlite3.connect(':memory:')
        db.execute(m.SCHEMA)
        m.write_rows(db,m.collect(Fake(),D,D))
        a,b=e.compare(db,D,D,D-m.DAY)
        self.assertEqual(a['paired_hours'],1)
        self.assertIsNone(b['mean_steps_per_reporting_day'])

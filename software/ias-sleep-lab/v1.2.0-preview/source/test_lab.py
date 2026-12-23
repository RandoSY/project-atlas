from unittest import TestCase
from unittest.mock import patch
from pathlib import Path
import sqlite3,tempfile
import lab as l
import ias as m
from datetime import date
D=date(2026,9,1)
def session(a,b):
    return {'interval':{'startTime':a,'endTime':b}}
S=session('2026-09-01T23:00:00-04:00','2026-09-02T07:00:00-04:00')
S.update(metadata={'mainSleep':True},summary={'minutesAsleep':'410','minutesAwake':'70','stagesSummary':[{'type':'AWAKE','count':'8'}]})

class Lab(TestCase):
    def test_join(self):
        r=l.metrics(D,[S,S|{'metadata':{}}],[])
        self.assertEqual((r['sleep_status'],r['awake'],r['awakenings']),('ok',70,8))
        self.assertEqual(l.metrics(D+l.DAY,[S],[])['sleep_status'],'missing')
        self.assertNotIn('asleep',l.metrics(D,[S,S],[]))
    def test_overlap(self):
        w=session('2026-09-01T16:50:00-04:00','2026-09-01T17:30:00-04:00')
        r=l.metrics(D,[S],[w,w])
        self.assertEqual((r['exercise'],r['late_exercise']),(40,30))
    def test_rank(self):
        self.assertEqual(l.rank([3,2,1,2]),[4,2.5,1,2.5])
    def test_upgrade_and_capture(self):
        with tempfile.TemporaryDirectory() as td,patch.object(l,'REAL',Path(td)/'old.sqlite3'):
            db=sqlite3.connect(l.REAL)
            db.execute(m.SCHEMA)
            db.close()
            db=l.database()
            self.assertEqual(len(list(Path(td).glob('pre-lab*'))),1)
            with patch.object(m,'connect'),patch.object(m,'collect',return_value=[]),patch.object(l,'pages',side_effect=[[[{'sleep':S}]],[]]*2):
                for _ in range(2):
                    l.capture(db,D,D)
            l.journal(db,D,dict(note='private',rested=4))
            row=l.report(db,D,D)[0]
            self.assertNotIn('note',row)
            self.assertEqual((row['awake'],row['rested']),(70,4))
            db.close()
            db=l.database(readonly=True)
            with self.assertRaises(sqlite3.OperationalError):
                db.execute('delete from journal')
            db.close()
    def test_low_n_and_constant(self):
        row={'day':str(D),'sleep_status':'ok','steps':1,'step_hours':14,'awake':30}
        for n in (2,20):
            self.assertIsNone(l.correlate([row]*n,'steps','awake')['rho'])

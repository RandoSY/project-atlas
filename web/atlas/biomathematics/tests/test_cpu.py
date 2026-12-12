import unittest, sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'cpu'))
from biomath import *
class TestBioMath(unittest.TestCase):
    def test_probability(self):
        self.assertEqual(fixation(1000,0),.0005)
        self.assertAlmostEqual(fixation(1000,.001),.002035,places=6)
        self.assertAlmostEqual(fixation(1000,-.001),.00003735,places=7)
        self.assertEqual(fixation(10000,-.1),0)
    def test_nucleotide(self):
        r=nucleotide(100000,42,'ACGT'); p=r['expected']
        self.assertLess(abs(r['observed']-p),5*math.sqrt(p*(1-p)/r['trials']))
        self.assertEqual(r,nucleotide(100000,42,'ACGT'))
    def test_drift(self):
        r=simulate(20,0,20000,500,42)
        self.assertEqual(r['fixed']+r['lost']+r['unresolved'],r['trials'])
        self.assertLess(abs(r['fixation_lower']-.025),5*math.sqrt(.025*.975/20000))
    def test_selection(self):
        a=simulate(30,-.05,10000,1000,4); b=simulate(30,.05,10000,1000,5)
        self.assertGreater(b['fixation_lower'],a['fixation_upper'])
        self.assertAlmostEqual(selected_frequency(.2,0),.2)
        self.assertAlmostEqual(selected_frequency(0,.02,0),0)
        self.assertAlmostEqual(selected_frequency(1,.02,0),1)
    def test_censoring(self):
        r=simulate(50,0,1000,1,42)
        self.assertGreater(r['unresolved'],0)
        self.assertEqual(r['fixation_upper']-r['fixation_lower'],r['unresolved']/r['trials'])
    def test_gulo(self):
        self.assertAlmostEqual(gulo_s(.5,.02,.04),0)
        self.assertLess(gulo_s(0,.02,.04),0)
        self.assertGreater(gulo_s(1,.02,.04),0)
    def test_scan(self):
        r=list(scan('ATG')); self.assertEqual(len(r),9)
        self.assertEqual(sum(x['kind']=='transition' for x in r),3)
        self.assertTrue(all(x['reference']!=x['alternate'] for x in r))
if __name__=='__main__': unittest.main(verbosity=2)

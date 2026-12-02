import sys
from pathlib import Path
import unittest
import itertools
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from genome_lab import census, profile, hypergeom_null, read_fasta

class Tests(unittest.TestCase):
    def test_census(self):
        _,a=read_fasta(Path(__file__).with_name('synthetic.fasta'))
        self.assertEqual(census(a), {'A':1000,'C':1000,'G':1000,'T':1000})
    def test_profile(self):
        a=np.array([1,1,0,0,1],dtype=np.uint8)
        np.testing.assert_array_equal(profile(a,2),[100,0])
    def test_exact_null_small(self):
        # Enumerate all 6 choose 3 placements; compare the sampled mean SD.
        values=[]
        for hits in itertools.combinations(range(6),3):
            a=np.zeros(6); a[list(hits)]=1
            values.append(profile(a,2).std())
        r=hypergeom_null(6,3,2,30000,42)
        self.assertAlmostEqual(r.mean(),np.mean(values),delta=0.5)
    def test_seed(self):
        np.testing.assert_array_equal(hypergeom_null(100,48,10,20,42),hypergeom_null(100,48,10,20,42))

if __name__=='__main__': unittest.main()

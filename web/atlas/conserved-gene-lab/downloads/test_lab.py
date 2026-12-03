"""Independent CPU and CUDA simulator regression tests. No biological claims."""
import os
os.environ['NUMBA_ENABLE_CUDASIM'] = '1'
import random
import unittest
from common import mask, score, AA, SCALE
from cpu import rankings as cpu_rankings
from gpu import rankings as gpu_rankings


def triples(seq):
    return {seq[i:i+3] for i in range(len(seq)-2)
            if all(c in AA for c in seq[i:i+3])}


class Regression(unittest.TestCase):
    def test_rankings(self):
        rng = random.Random(42)
        seqs = [''.join(rng.choices(list(AA)+['X'], k=rng.randrange(0, 90)))
                for _ in range(24)]
        a = ['AAA', 'XXX', 'ACDEFGHIKLMNPQRSTVWY', 'ACXDE'] + seqs[:8]
        b = ['AAA', 'AAA', 'XXX', 'ACDEFGHIKLMNPQRSTVWY'] + seqs[8:]
        am, bm = list(map(mask, a)), list(map(mask, b))
        expected = []
        for i, x in enumerate(a):
            pairs = []
            for j, y in enumerate(b):
                u, v = triples(x), triples(y)
                s = SCALE*len(u & v)//len(u | v) if u | v else 0
                self.assertEqual(score(am[i], bm[j]), s)
                pairs.append((s, j))
            expected.append(sorted(pairs, key=lambda p: (-p[0], p[1])))
        for top, batch in [(1, 5), (7, 4), (30, 7)]:
            target = [r[:top] for r in expected]
            self.assertEqual(list(cpu_rankings(am, bm, top)), target)
            self.assertEqual(list(gpu_rankings(am, bm, top, batch)), target)


if __name__ == '__main__':
    unittest.main(verbosity=2)

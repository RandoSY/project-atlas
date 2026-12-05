"""Flagship fumarase replay: real alignment and eleven composition-preserving controls.
Uses the same local alignment settings as experiment.py. No downloads during analysis.
"""
from pathlib import Path
import random
import hashlib
import json
import Bio
from Bio import Align, SeqIO
from Bio.Align import substitution_matrices

path = Path(__file__).with_name("fumarase.fa")
records = list(SeqIO.parse(path, "fasta"))
a, b = (str(r.seq) for r in records)
aligner = Align.PairwiseAligner(mode="local", substitution_matrix=substitution_matrices.load("BLOSUM62"), open_gap_score=-11, extend_gap_score=-1)

def measure(target):
    # Identity counts exact matches over alignment columns (including gaps).
    # Coverage prevents a short chance match from passing the teaching test.
    r = aligner.align(a, target)[0]
    n = r.counts().identities
    coverage = [100 * (row[-1] - row[0]) / length for row, length in zip(r.coordinates, (len(a), len(target)))]
    identity = 100 * n / r.length
    return dict(identical=n, columns=r.length, identity=identity,
                ecoli_coverage=round(float(coverage[0]), 2), human_coverage=round(float(coverage[1]), 2),
                score=float(r.score), passes=bool(identity >= 55 and min(coverage) >= 80),
                ecoli_aligned=r[0], human_aligned=r[1])

real = measure(b)
controls = []
for seed in [42, *range(100, 110)]:
    # Shuffle residue order, not composition; a control is not a new organism.
    residues = list(b)
    random.Random(seed).shuffle(residues)
    row = measure("".join(residues))
    row.pop("ecoli_aligned")
    row.pop("human_aligned")
    controls.append(dict(seed=seed, **row))
print(json.dumps(dict(biopython=Bio.__version__, data_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), actual=real, controls=controls), indent=2))

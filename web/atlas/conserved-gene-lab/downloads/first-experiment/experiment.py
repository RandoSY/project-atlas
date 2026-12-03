"""Compare two real protein sequences. Optional: python experiment.py another.fa"""
from pathlib import Path
import random
import sys
from Bio import Align, SeqIO
from Bio.Align import substitution_matrices

source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("fumarase.fa")
records = list(SeqIO.parse(source, "fasta"))
if len(records) != 2 or any(not r.seq for r in records):
    raise SystemExit("Supply a FASTA file containing exactly two nonempty proteins.")
a, b = (str(r.seq).upper() for r in records)
if any(set(s) - set("ACDEFGHIKLMNPQRSTVWY") for s in (a, b)):
    raise SystemExit("Use only the 20 standard amino-acid letters.")
aligner = Align.PairwiseAligner(mode="local", substitution_matrix=substitution_matrices.load("BLOSUM62"), open_gap_score=-11, extend_gap_score=-1)

def measure(label, target):
    matches = aligner.align(a, target)
    if aligner.score(a, target) <= 0:
        print(f"{label}: no positive-scoring alignment; criterion NOT MET")
        return
    r = matches[0]
    identical = r.counts().identities
    identity = 100 * identical / r.length
    q, s = [100 * (row[-1] - row[0]) / length for row, length in zip(r.coordinates, (len(a), len(target)))]
    print(f"{label}: {identical}/{r.length} identical = {identity:.2f}%")
    print(f"Coverage: {q:.2f}% and {s:.2f}%")
    print("Criterion:", "MET" if identity >= 55 and min(q, s) >= 80 else "NOT MET")

print(f"Proteins: {records[0].id} ({len(a)} residues), {records[1].id} ({len(b)} residues)")
measure("Actual proteins", b)
shuffled = list(b)
random.Random(42).shuffle(shuffled)
measure("Shuffled control", "".join(shuffled))

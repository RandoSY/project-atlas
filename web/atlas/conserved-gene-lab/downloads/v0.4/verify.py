"""Independent replay of v0.4 archived alignments using Biopython.
Install: python -m pip install biopython
Run: python verify.py
The execution record used a separate affine-gap implementation, with one
deterministic optimal traceback. Biopython may choose different tied paths.
"""
import json, math
from pathlib import Path
from Bio import Align, SeqIO
from Bio.Align import substitution_matrices
root=Path(__file__).resolve().parent
report=json.loads((root/"results.json").read_text(encoding="utf-8"))
seq={r.id.split("|")[1]:str(r.seq) for r in SeqIO.parse(root/"reference.fa","fasta")}
aligner=Align.PairwiseAligner(mode="local",substitution_matrix=substitution_matrices.load("BLOSUM62"),open_gap_score=-11,extend_gap_score=-1)
seed=20261203
def shuffle(s):
    global seed
    a=list(s)
    for i in range(len(a)-1,0,-1):
        seed=(seed*1664525+1013904223)&0xffffffff
        j=(seed*(i+1))//4294967296
        a[i],a[j]=a[j],a[i]
    return "".join(a)
def passes(i,q,s):
    return i>=55 and q>=80 and s>=80
def check(a,b,expected):
    r=aligner.align(a,b)[0]
    c=r.counts()
    identity=100*c.identities/r.length if r.length else 0
    q=100*(r.coordinates[0,-1]-r.coordinates[0,0])/len(a)
    s=100*(r.coordinates[1,-1]-r.coordinates[1,0])/len(b)
    assert math.isclose(r.score,expected["score"]), (r.score,expected["score"])
    same=all(math.isclose(x,expected[k],abs_tol=1e-8) for x,k in ((identity,"identity_pct"),(q,"coverage_ecoli"),(s,"coverage_human")))
    return same,passes(identity,q,s)
n=nc=identical=tied=cp=positive=0
for p in report["pairs"]:
    if p["status"]!="measured": continue
    a,b=seq[p["ecoli_current"]],seq[p["human_accession"]]
    assert a==report["records"][p["ecoli_current"]]["sequence"]
    assert b==report["records"][p["human_accession"]]["sequence"]
    same,passed=check(a,b,p)
    n+=1; identical+=same; tied+=not same; positive+=passed
    print(p["ecoli_gene"],p["human_gene"],"score verified", "same metrics" if same else "alternate optimal alignment")
    for c in p["controls"]:
        same,passed=check(a,shuffle(b),c)
        nc+=1; identical+=same; tied+=not same; cp+=passed
print(json.dumps({"real_pairs":n,"real_passes":positive,"shuffled_controls":nc,"control_passes":cp,"same_alignment_metrics":identical,"alternate_optimal_metrics":tied},indent=2))
assert n==11 and positive==11 and nc==110 and cp==0

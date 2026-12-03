"""Reproduce the first real-protein benchmark. Run: pip install biopython; python reproduce_fumarase.py"""
from pathlib import Path
from Bio import SeqIO, Align
from Bio.Align import substitution_matrices
import json
a,b = list(SeqIO.parse(Path(__file__).with_name("fumarase_reference.fa"),"fasta"))
aligner = Align.PairwiseAligner(mode="local",substitution_matrix=substitution_matrices.load("BLOSUM62"),open_gap_score=-11,extend_gap_score=-1)
r=aligner.align(a.seq,b.seq)[0]
c=r.counts()
out={"ecoli_accession":a.id,"human_accession":b.id,"ecoli_length":len(a),"human_length":len(b),"alignment_columns":r.length,"identities":c.identities,"mismatches":c.mismatches,"gaps":c.gaps,"identity_pct":100*c.identities/r.length,"ecoli_coverage_pct":100*(r.coordinates[0,-1]-r.coordinates[0,0])/len(a),"human_coverage_pct":100*(r.coordinates[1,-1]-r.coordinates[1,0])/len(b),"alignment_score":r.score,"published_identity_pct":60}
print(json.dumps(out,indent=2))
print(r)

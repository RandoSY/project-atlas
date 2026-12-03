"""Exploratory conservation inventory from v0.2 validate.py output; stdlib only."""
import argparse, csv, hashlib, json, math
from pathlib import Path
from common import read_fasta, accession

LEVELS = (25, 40, 60, 80, 90, 95, 100)

def summarize(rows, ecoli, human):
    bins = {t: [set(), set()] for t in LEVELS}
    broad = [set(), set()]
    exact = [set(), set()]
    pairs = set()
    for r in rows:
        e, h = r["ecoli_accession"], r["human_accession"]
        if e not in ecoli or h not in human:
            raise ValueError("Hit accession not present in specified input subset")
        i, q, s, ev = (float(r[k]) for k in ("identity_pct", "ecoli_coverage_pct", "human_coverage_pct", "evalue"))
        if not all(math.isfinite(x) for x in (i,q,s,ev)) or not all(0 <= x <= 100 for x in (i,q,s)) or ev < 0:
            raise ValueError("Invalid alignment metrics")
        if ev > 1e-5 or i < 25 or min(q,s) < 50:
            continue
        pairs.add((e,h)); broad[0].add(e); broad[1].add(h)
        if min(q,s) >= 80:
            for t in LEVELS:
                if i >= t:
                    bins[t][0].add(e); bins[t][1].add(h)
        if ecoli[e] == human[h]:
            exact[0].add(e); exact[1].add(h)
    def counts(sets):
        return {"ecoli":len(sets[0]),"human":len(sets[1]),
                "ecoli_pct":100*len(sets[0])/len(ecoli),
                "human_pct":100*len(sets[1])/len(human)}
    return {"denominators":{"ecoli":len(ecoli),"human":len(human)},
            "accepted_unique_pairs":len(pairs), "broad_50pct_coverage":counts(broad),
            "both_80pct_coverage_cumulative":{str(t):counts(bins[t]) for t in LEVELS},
            "exact_full_sequence_among_accepted_hits":counts(exact),
            "units":"representative protein accessions; not verified distinct genes"}

def records(path, limit=0):
    r = read_fasta(path)
    if limit: r = r[:limit]
    d = {accession(h): s for h,s in r}
    if len(d) != len(r): raise ValueError("Duplicate accession in input FASTA")
    return d

def self_test():
    def row(e,h,i,q=100,s=100,ev=1e-20):
        return dict(ecoli_accession=e,human_accession=h,identity_pct=i,ecoli_coverage_pct=q,human_coverage_pct=s,evalue=ev)
    r = summarize([row("e1","h1",100),row("e1","h2",95),row("e1","h1",100),
                   row("e2","h2",100,50,50),row("e2","h1",99,ev=1)],
                  {"e1":"ACD","e2":"EFG"},{"h1":"ACD","h2":"AAA"})
    assert r["accepted_unique_pairs"] == 3
    assert r["broad_50pct_coverage"]["ecoli"] == 2
    assert r["both_80pct_coverage_cumulative"]["95"]["ecoli"] == 1
    assert r["both_80pct_coverage_cumulative"]["95"]["human"] == 2
    assert r["exact_full_sequence_among_accepted_hits"]["ecoli"] == 1
    print("Synthetic inventory self-test passed")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ecoli",default="ecoli.fasta.gz"); p.add_argument("--human",default="human.fasta.gz")
    p.add_argument("--limit",type=int,default=0); p.add_argument("--hits")
    p.add_argument("--out",default="inventory.json"); p.add_argument("--self-test",action="store_true")
    a = p.parse_args()
    if a.self_test: self_test(); return
    if not a.hits or a.limit < 0: p.error("Provide --hits and nonnegative --limit matching validate.py")
    e,h = records(a.ecoli,a.limit),records(a.human)
    with open(a.hits,encoding="utf-8",newline="") as f: r = summarize(csv.DictReader(f),e,h)
    r["sha256"] = {k:hashlib.sha256(Path(v).read_bytes()).hexdigest() for k,v in (("ecoli",a.ecoli),("human",a.human),("hits",a.hits))}
    r["limit"] = a.limit
    r["warning"] = "Exploratory counts from rounded, single-HSP BLASTP CSV; similarity is not direct transfer."
    Path(a.out).write_text(json.dumps(r,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(r,indent=2))

if __name__ == "__main__": main()

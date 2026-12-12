#!/usr/bin/env python3
"""ATLAS BioMathematics: CPU reference; requires NumPy."""
import argparse, csv, math, sys
import numpy as np

def fixation(n, s):
    """Weak-selection diffusion approximation; heterozygote fitness 1+s."""
    if s == 0: return 1/(2*n)
    if s > 0: return math.expm1(-2*s)/math.expm1(-4*n*s)
    a, b = -2*s, -4*n*s
    return math.exp(a-b)*(-math.expm1(-a))/(-math.expm1(-b))

def selected_frequency(p, s, h=.5):
    q=1-p
    return (p*p*(1+2*s)+p*q*(1+2*h*s))/(q*q+2*p*q*(1+2*h*s)+p*p*(1+2*s))

def nucleotide(trials, seed, target):
    rng=np.random.default_rng(seed); matches=0
    t=np.array(['ACGT'.index(x) for x in target])
    for start in range(0,trials,100000):
        x=rng.integers(0,4,size=(min(100000,trials-start),len(t)),dtype=np.int8)
        matches+=int(np.all(x==t,axis=1).sum())
    return dict(model='iid_uniform',target=target,trials=trials,matches=matches,observed=matches/trials,expected=4.**-len(t),seed=seed)

def simulate(n,s,trials,generations,seed,h=.5):
    rng=np.random.default_rng(seed); m=2*n
    k=np.ones(trials,dtype=np.int64)
    for gen in range(generations):
        active=np.flatnonzero((k>0)&(k<m))
        if not len(active): break
        p=k[active]/m
        q=np.clip(selected_frequency(p,s,h),0,1)
        k[active]=rng.binomial(m,q)
    fixed=int((k==m).sum()); lost=int((k==0).sum()); unresolved=trials-fixed-lost
    return dict(N=n,s=s,h=h,trials=trials,max_generations=generations,seed=seed,fixed=fixed,lost=lost,unresolved=unresolved,fixation_lower=fixed/trials,fixation_upper=(fixed+unresolved)/trials,diffusion_approx=fixation(n,s) if h==.5 else '')

def gulo_s(diet,benefit,penalty):
    return (benefit-penalty*(1-diet))/2

def scan(seq):
    for i,base in enumerate(seq):
        for alt in 'ACGT':
            if alt==base: continue
            yield dict(position=i+1,reference=base,alternate=alt,kind='transition' if (base+alt) in ('AG','GA','CT','TC') else 'transversion')

def emit(rows):
    rows=iter(rows); first=next(rows,None)
    if first is None: return
    w=csv.DictWriter(sys.stdout,fieldnames=list(first)); w.writeheader(); w.writerow(first); w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='mode',required=True)
    a=sub.add_parser('nucleotide'); a.add_argument('--target',default='ACGT'); a.add_argument('--trials',type=int,default=100000); a.add_argument('--seed',type=int,default=42)
    a=sub.add_parser('scan'); a.add_argument('--sequence',default='ATGGCCTAA')
    for mode in ('drift','selection','gulo'):
        a=sub.add_parser(mode); a.add_argument('--population',type=int,default=50); a.add_argument('--trials',type=int,default=10000); a.add_argument('--generations',type=int,default=1000); a.add_argument('--seed',type=int,default=42)
        if mode=='selection': a.add_argument('--s',type=float,default=.01); a.add_argument('--dominance',type=float,default=.5)
        if mode=='gulo': a.add_argument('--benefit',type=float,default=.02); a.add_argument('--penalty',type=float,default=.04); a.add_argument('--dominance',type=float,default=0.)
    a=p.parse_args()
    if a.mode in ('nucleotide','scan'):
        seq=(a.target if a.mode=='nucleotide' else a.sequence).upper()
        if not seq or any(x not in 'ACGT' for x in seq): p.error('use only A,C,G,T')
        if a.mode=='scan': emit(scan(seq)); return
        if len(seq)>30 or a.trials<1 or a.seed<0: p.error('target length 1..30, trials positive, seed nonnegative')
        emit([nucleotide(a.trials,a.seed,seq)]); return
    if not 1<=a.population<=10000 or not 1<=a.trials<=10000000 or a.generations<1 or a.seed<0: p.error('population 1..10000, trials 1..10000000, generations positive, seed nonnegative')
    n,t,g,seed=a.population,a.trials,a.generations,a.seed
    h=getattr(a,'dominance',.5)
    if not 0<=h<=1: p.error('dominance must be 0..1')
    if a.mode=='gulo':
        if not (0<=a.benefit<=.2 and 0<=a.penalty<=.2): p.error('benefit and penalty must be 0..0.2')
        emit(dict(diet=d,benefit=a.benefit,penalty=a.penalty,**simulate(n,gulo_s(d,a.benefit,a.penalty),t,g,seed+i,h)) for i,d in enumerate([0,.25,.5,.75,1]))
    else:
        s=0 if a.mode=='drift' else a.s
        if not -.1<=s<=.1: p.error('s must be -0.1..0.1')
        emit([simulate(n,s,t,g,seed,h)])

if __name__=='__main__': main()

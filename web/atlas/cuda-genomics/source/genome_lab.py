"""Atlas: nucleotide census, GC profile, composition-preserving null test."""
import argparse
import csv
import hashlib
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
import numpy as np

ROOT = Path(__file__).resolve().parent
ACCESSION = 'NC_000913.3'
URL = ('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore'
       '&id=NC_000913.3&rettype=fasta&retmode=text')
REFERENCE = {'A': 1142742, 'C': 1180091, 'G': 1177437, 'T': 1141382}

def read_fasta(path):
    lines = Path(path).read_text(encoding='ascii').splitlines()
    if not lines or not lines[0].startswith('>') or any(x.startswith('>') for x in lines[1:]):
        raise ValueError('Expected one FASTA record')
    dna = ''.join(''.join(x.split()) for x in lines[1:]).upper().encode('ascii')
    a = np.frombuffer(dna, dtype=np.uint8)
    if not len(a) or not np.isin(a, np.frombuffer(b'ACGT', dtype=np.uint8)).all():
        raise ValueError('Empty sequence or non-ACGT bases; this lab requires unambiguous DNA')
    return lines[0][1:], a

def census(a):
    return {b: int(np.count_nonzero(a == ord(b))) for b in 'ACGT'}

def profile(a, width):
    n = len(a)//width
    return 100 * a[:n*width].reshape(n,width).mean(axis=1, dtype='float64')

def hypergeom_null(total, gc, width, trials, seed):
    # Exact joint distribution of counts in disjoint windows under uniform permutation.
    # Sequential conditional draws, vectorized over independent trials.
    rng = np.random.default_rng(seed)
    left = np.full(trials, gc, dtype=np.int64)
    remaining = total
    s = np.zeros(trials, dtype=np.float64)
    ss = np.zeros(trials, dtype=np.float64)
    n = total//width
    for _ in range(n):
        k = rng.hypergeometric(left, remaining-left, width)
        left -= k
        remaining -= width
        s += k
        ss += k.astype(np.float64)**2
    return (100/width)*np.sqrt(np.maximum(ss/n-(s/n)**2, 0))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--backend', choices=['cpu','gpu'], default='cpu')
    p.add_argument('--method', choices=['shuffle','hypergeom'], default='shuffle')
    p.add_argument('--trials', type=int, default=1000)
    p.add_argument('--width', type=int, default=1000)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--fasta', type=Path, help='Local single-record FASTA (custom data)')
    p.add_argument('--out', type=Path, help='New output directory; must not already exist')
    p.add_argument('--show', action='store_true')
    args = p.parse_args()
    if args.trials < 1 or args.width < 1 or not 0 <= args.seed < 2**32:
        p.error('Positive trials and width; seed in [0, 2**32) required')
    if args.backend == 'gpu' and args.method == 'hypergeom':
        p.error('Hypergeometric implementation is CPU-only; use GPU with shuffle')
    xp = np
    device = None
    if args.backend == 'gpu':
        import cupy as xp
        device = xp.cuda.runtime.getDeviceProperties(0)['name']
        if isinstance(device, bytes): device = device.decode()
        print('GPU:', device, 'compute capability:', xp.cuda.Device(0).compute_capability)
    path = args.fasta or ROOT/'data'/f'{ACCESSION}.fasta'
    if args.fasta is None and not path.exists():
        print('Downloading', ACCESSION, flush=True)
        with urlopen(URL, timeout=90) as response:
            raw = response.read()
        tmp = path.with_suffix('.tmp')
        tmp.write_bytes(raw)
        header, a = read_fasta(tmp)
        if header.split()[0] != ACCESSION or census(a) != REFERENCE:
            tmp.unlink(missing_ok=True)
            raise ValueError('Downloaded reference does not match expected accession/census')
        tmp.replace(path)
    header, a = read_fasta(path)
    counts = census(a)
    if args.fasta is None and (header.split()[0] != ACCESSION or counts != REFERENCE):
        raise ValueError('Cached reference failed accession/census check; inspect data file')
    n = len(a)//args.width
    if n < 2: p.error('At least two complete windows required')
    binary = ((a == ord('G')) | (a == ord('C'))).astype(np.uint8)
    actual = profile(binary, args.width)
    actual_sd = float(actual.std())
    average = 100*float(binary.mean())
    rng = np.random.default_rng(args.seed)
    single = profile(rng.permutation(binary), args.width)
    print('Genome size:', len(a), 'Census:', counts, 'GC %:', average)
    print('Windows:', n, 'Excluded tail bases:', len(a)%args.width)
    print('Actual SD:', actual_sd, 'Single shuffled SD:', single.std())
    print('Monte Carlo:', args.backend, args.method, args.trials, 'trials', flush=True)
    if args.method == 'hypergeom':
        t = time.perf_counter()
        results = hypergeom_null(len(a), counts['G']+counts['C'], args.width, args.trials, args.seed)
        elapsed = time.perf_counter()-t
    else:
        g = xp.asarray(binary)
        # Validate same observed profile, warm up RNG and reduction, exclude transfer/compile.
        observed = profile(g,args.width)
        if args.backend == 'gpu': observed = xp.asnumpy(observed)
        np.testing.assert_allclose(observed, actual, atol=1e-10, rtol=1e-10)
        xp.random.seed(args.seed)
        _ = profile(xp.random.permutation(g),args.width).std()
        if args.backend == 'gpu': xp.cuda.Device().synchronize()
        xp.random.seed(args.seed)
        r = xp.empty(args.trials, dtype=xp.float64)
        t = time.perf_counter()
        for i in range(args.trials):
            r[i] = profile(xp.random.permutation(g),args.width).std()
            if (i+1)%100 == 0:
                if args.backend == 'gpu': xp.cuda.Device().synchronize()
                print(f'{i+1}/{args.trials}', flush=True)
        if args.backend == 'gpu': xp.cuda.Device().synchronize()
        elapsed = time.perf_counter()-t
        results = xp.asnumpy(r) if args.backend == 'gpu' else r
    if not np.isfinite(results).all(): raise RuntimeError('Nonfinite results')
    exceed = int(np.sum(results >= actual_sd))
    summary = dict(version='1.0', source=str(path), fasta_header=header,
        sequence_sha256=hashlib.sha256(a.tobytes()).hexdigest(), length=len(a), counts=counts,
        gc_percent=average, width=args.width, windows=n, excluded_tail=len(a)%args.width,
        trials=args.trials, seed=args.seed, backend=args.backend, method=args.method,
        actual_sd=actual_sd, single_shuffle_sd=float(single.std()), null_mean=float(results.mean()),
        null_min=float(results.min()), null_max=float(results.max()), exceedances=exceed,
        p_value=(exceed+1)/(args.trials+1), elapsed_seconds=elapsed,
        trials_per_second=args.trials/elapsed, python=sys.version, numpy=np.__version__,
        cupy=xp.__version__ if args.backend=='gpu' else None, gpu=device,
        platform=platform.platform(), utc=datetime.now(timezone.utc).isoformat())
    if args.backend == 'gpu':
        summary.update(cuda_driver=xp.cuda.runtime.driverGetVersion(), cuda_runtime=xp.cuda.runtime.runtimeGetVersion())
    out = args.out or ROOT/'results'/f"{datetime.now(timezone.utc):%Y%m%dT%H%M%S%fZ}_{args.backend}_{args.method}"
    out.mkdir(parents=True, exist_ok=False)
    (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    with (out/'gc_windows.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['start_base_0based','actual_gc_percent','shuffled_gc_percent'])
        w.writerows(zip(np.arange(n)*args.width,actual,single))
    with (out/'null_trials.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['trial','gc_sd_percentage_points']); w.writerows(enumerate(results,1))
    import matplotlib
    if not args.show: matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    x=np.arange(n)*args.width/1000
    fig,ax=plt.subplots(figsize=(12,4)); ax.plot(x,actual,lw=.6); ax.axhline(average,color='red',ls='--',label='Genome average'); ax.set(xlabel='Window start (kb)',ylabel='GC (%)',title='01 | Genome GC distribution'); ax.legend(); fig.tight_layout(); fig.savefig(out/'01_gc_profile.png',dpi=150)
    fig,ax=plt.subplots(figsize=(12,4)); ax.plot(x,actual,lw=.6,alpha=.7,label='Actual'); ax.plot(x,single,lw=.6,alpha=.7,label='Shuffled GC labels'); ax.set(xlabel='Window start (kb)',ylabel='GC (%)',title='02 | Composition versus arrangement'); ax.legend(); fig.tight_layout(); fig.savefig(out/'02_comparison.png',dpi=150)
    fig,axes=plt.subplots(1,2,figsize=(12,4)); axes[0].hist(results,bins=min(40,args.trials)); axes[0].set(title='Null distribution (detail)',xlabel='GC SD (percentage points)',ylabel='Trials'); axes[1].hist(results,bins=min(40,args.trials)); axes[1].axvline(actual_sd,color='red',label='Actual genome'); axes[1].set(title='Observed versus null',xlabel='GC SD (percentage points)'); axes[1].legend(); fig.tight_layout(); fig.savefig(out/'03_monte_carlo.png',dpi=150)
    print(json.dumps(summary,indent=2)); print('Saved:',out)
    if args.show: plt.show()
    plt.close('all')

if __name__ == '__main__': main()

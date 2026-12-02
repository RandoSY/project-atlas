"""Compare like-for-like saved run summaries; use explicit directories."""
import argparse
import json
import statistics
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('runs', nargs='+', type=Path, help='Result directories or summary.json files')
a=p.parse_args()
groups={}; reference=None
for path in a.runs:
    d=json.loads((path/'summary.json' if path.is_dir() else path).read_text())
    key=tuple(d[k] for k in ('version','sequence_sha256','width','trials','seed'))
    if reference is None: reference=key
    if key!=reference: p.error('Runs differ in sequence, version, width, trials or seed')
    group=(d['backend'],d['method'])
    groups.setdefault(group,[]).append(d['elapsed_seconds'])
medians={k:statistics.median(v) for k,v in groups.items()}
for k,v in groups.items(): print(f'{k[0]} / {k[1]}: median {medians[k]:.6f} s ({len(v)} run(s))')
base=medians.get(('cpu','shuffle'))
if base is not None:
    for k in [('gpu','shuffle'),('cpu','hypergeom')]:
        if k in medians: print(f'CPU shuffle / {k[0]} {k[1]}: {base/medians[k]:.3f}x')
print('Measured loop time only. Use at least 3 runs per configuration on the same host.')

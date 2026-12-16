"""Run python analyze.py model-1.csv or use your own two-column numeric CSV."""
import csv
import math
from pathlib import Path
from statistics import linear_regression
import sys
import matplotlib.pyplot as plt

if len(sys.argv) != 2:
    sys.exit("Supply a CSV filename. Python 3.10+ and matplotlib required.")
path = Path(sys.argv[1])
with path.open(encoding="utf-8-sig", newline="") as f:
    reader = csv.reader(f)
    try:
        xlabel, ylabel = next(reader)
        pairs = [(float(a), float(b)) for a, b in reader if a.strip() or b.strip()]
    except (ValueError, StopIteration):
        sys.exit("Expected two column labels followed by numeric pairs.")
if len(set(x for x, y in pairs)) < 2 or not all(math.isfinite(v) for p in pairs for v in p):
    sys.exit("Use finite numbers and at least two different x values.")
x, y = zip(*pairs)
m, b = linear_regression(x, y)
print(f"Overall linear fit: slope {m:.5g}, intercept {b:.5g}. Check for curvature.")
fig, ax = plt.subplots(layout="constrained")
ax.scatter(x, y, color="#10655d", label="CSV points")
ends = [min(x), max(x)]
ax.plot(ends, [m*t+b for t in ends], "--", color="#ae5525", label="Straight fit")
ax.set(xlabel=xlabel, ylabel=ylabel, title=path.stem)
ax.legend()
fig.savefig(path.with_suffix(".png"), dpi=150)

"""Independent ATLAS verifier. Run python3 verify.py [atlas-orders.json]."""
import itertools, json, sys
from collections import Counter
from statistics import mean, median

def train(order):
    # Analytic NOR check: 000 is on and all three singletons are off.
    # All weights are then negative, so every larger subset is off too.
    a = b = c = bias = 0
    for step in range(256):
        x = order[step % 8]
        i, j, k = x >> 2, (x >> 1) & 1, x & 1
        predicted = int(bias + a*i + b*j + c*k >= 0)
        error = int(x == 0) - predicted
        a, b, c, bias = a+i*error, b+j*error, c+k*error, bias+error
        if bias >= 0 and bias + max(a,b,c) < 0:
            return step+1
    raise RuntimeError(order)

def main():
    counts = Counter(train(p) for p in itertools.permutations(range(8)))
    if train(list(range(8))) != 25 or sum(counts.values()) != 40320:
        raise SystemExit("Baseline or coverage failed")
    print(sorted(counts.items()))
    print("Mean", mean(counts.elements()), "median", median(counts.elements()))
    if len(sys.argv)>1:
        with open(sys.argv[1],encoding="utf-8") as f:
            r=json.load(f)
        if (r["tested"]!=40320 or r["failed"]!=0 or
            r["freq"]!={str(k):v for k,v in counts.items()}):
            raise SystemExit("Mismatch. Inspect the experiment before reporting.")
        print("All 24 frequency bins agree.")
if __name__=="__main__":
    main()

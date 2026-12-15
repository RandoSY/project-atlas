#!/usr/bin/env python3
"""Compare all rows and columns from two ATLAS confinement sweep CSVs."""
import csv, math, sys
from itertools import zip_longest

FIELDS = "T_keV,n_1e20_m3,reactivity_m3_s,stored_MJ,alpha_MW,required_tau_s,no_external_tau_s".split(",")
def compare(left, right):
    count = 0
    max_tau = 0.0
    with open(left, encoding="utf-8-sig", newline="") as a, open(right, encoding="utf-8-sig", newline="") as b:
        x, y = csv.DictReader(a), csv.DictReader(b)
        if x.fieldnames != FIELDS or y.fieldnames != FIELDS:
            raise ValueError("Unexpected CSV header")
        for count, (r, s) in enumerate(zip_longest(x, y), 1):
            if r is None or s is None:
                raise ValueError(f"Different row counts at row {count}")
            for key in FIELDS:
                u, v = float(r[key]), float(s[key])
                tol = 1e-34 if key == "reactivity_m3_s" else 1e-10
                if not (math.isfinite(u) and math.isfinite(v) and math.isclose(u, v, rel_tol=1e-10, abs_tol=tol)):
                    raise ValueError(f"Row {count}, {key}: {u} vs {v}")
                if key.endswith("tau_s"):
                    max_tau = max(max_tau, abs(u-v))
    if not count:
        raise ValueError("No data rows")
    print(f"PASS: {count} rows, all seven columns; max confinement difference {max_tau:.3g} s")
    return count

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python compare_balance.py reference.csv candidate.csv")
    try:
        compare(sys.argv[1], sys.argv[2])
    except (ValueError, OSError, TypeError) as exc:
        sys.exit(f"FAIL: {exc}")

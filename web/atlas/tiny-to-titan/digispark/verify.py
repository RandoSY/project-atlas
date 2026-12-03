#!/usr/bin/env python3
"""Check every cell against the independent Rule 30 Boolean expression."""
import argparse
from pathlib import Path

def reference():
    a = [0] * 65
    a[32] = 1
    for _ in range(32):
        yield ''.join('#' if x else '.' for x in a)
        p = [0] + a + [0]
        a = [p[i] ^ (p[i+1] | p[i+2]) for i in range(65)]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    actual = args.capture.read_text(encoding="ascii").splitlines()
    expected = list(reference())
    if len(actual) != len(expected):
        parser.exit(1, f"FAIL: expected 32 rows, got {len(actual)}\n")
    for t, (got, want) in enumerate(zip(actual, expected)):
        if got != want:
            parser.exit(1, f"FAIL: row {t} differs\nexpected: {want}\nactual:   {got}\n")
    print("PASS: all 2080 cells match the Rule 30 reference.")
if __name__ == "__main__":
    main()

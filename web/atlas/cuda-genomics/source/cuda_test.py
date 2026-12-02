"""Exact integer acceptance test; no silent GPU fallback."""
import argparse
import time
import numpy as np

EXPECTED = 333332833333500000

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--backend', choices=['cpu', 'gpu'], default='cpu')
    args = p.parse_args()
    xp = np
    if args.backend == 'gpu':
        import cupy as xp
        xp.show_config()
        print('GPU:', xp.cuda.runtime.getDeviceProperties(0)['name'])
        print('Compute capability:', xp.cuda.Device(0).compute_capability)
    def compute():
        a = xp.arange(1_000_000, dtype=xp.int64)
        return int((a * a).sum())
    result = compute()  # warm-up, including CUDA initialization
    if result != EXPECTED:
        raise RuntimeError(f'Incorrect result: {result}')
    start = time.perf_counter()
    for _ in range(20):
        result = compute()  # scalar conversion synchronizes GPU
        if result != EXPECTED:
            raise RuntimeError('Arithmetic check failed')
    print('Result:', result)
    print('Mean time including scalar retrieval (ms):', (time.perf_counter()-start)*50)
    print(args.backend.upper(), 'TEST PASSED')

if __name__ == '__main__': main()

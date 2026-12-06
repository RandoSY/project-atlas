"""Lab 01: NumPy CPU reference and optional CUDA comparison."""
import argparse, pathlib, subprocess, tempfile, time, json, statistics
import numpy as np
p=argparse.ArgumentParser()
p.add_argument('--size',type=int,default=256)
p.add_argument('--repeats',type=int,default=5)
p.add_argument('--gpu',help='Path to compiled CUDA executable')
a=p.parse_args()
n=a.size
if not 1<=n<=2048 or not 1<=a.repeats<=30: p.error('size 1..2048; repeats 1..30')
rng=np.random.default_rng(42)
A=rng.uniform(-1,1,(n,n)).astype(np.float32)
B=rng.uniform(-1,1,(n,n)).astype(np.float32)
C=A@B
times=[]
for _ in range(a.repeats):
    t=time.perf_counter(); C=A@B; times.append((time.perf_counter()-t)*1000)
cpu=statistics.median(times)
record={'size':n,'seed':42,'repeats':a.repeats,'cpu_numpy_median_ms':cpu,'three_matrix_bytes':3*n*n*4}
if a.gpu:
    exe=str(pathlib.Path(a.gpu).resolve())
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d)
        A.tofile(d/'a.bin'); B.tofile(d/'b.bin')
        output=subprocess.check_output([exe,str(n),str(a.repeats),str(d/'a.bin'),str(d/'b.bin'),str(d/'c.bin')],text=True)
        gpu=json.loads(output)
        G=np.fromfile(d/'c.bin',dtype=np.float32).reshape(n,n)
        ok=bool(np.allclose(C,G,rtol=1e-4,atol=1e-3))
        record.update(gpu)
        record.update(max_abs_error=float(np.max(np.abs(C-G))),agreement=ok,
            kernel_speedup=cpu/gpu['gpu_kernel_median_ms'] if gpu['gpu_kernel_median_ms'] else None,
            transfer_inclusive_speedup=cpu/gpu['gpu_transfer_inclusive_median_ms'] if gpu['gpu_transfer_inclusive_median_ms'] else None)
        print(json.dumps(record,indent=2))
        if not ok: raise SystemExit(1)
else:
    record['gpu_status']='not run'
    print(json.dumps(record,indent=2))

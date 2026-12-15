# ATLAS Fusion Core v0.1

Browser-first normalized particle orbit, slab heat diffusion, CPU reference ensemble, and a separate native CUDA implementation of the orbit kernel. The browser does not use CUDA. The default native case contains 65,536 independent trajectories, each with 1,000 Boris magnetic rotation steps. The normalized magnetic field is uniform along +z, q/m=1, speed=1, dt=0.04. Index mapping is deterministic; the browser samples IDs 0,257,...,65535. Match by ID when comparing CSVs. The native CPU mode and GPU kernel use the same HD function. Run both with identical --n and compare x,y,z,vx,vy,vz (absolute tolerance 1e-8); no actual GPU timings are supplied. The 17 native CPU spot checks are not a full CSV comparison. The diffusion reference is a normalized slab with cold boundaries, not a tokamak transport model; it is browser CPU only. The triple product illustration uses relative arithmetic, not an ignition criterion. The linked plant model does not take calculated orbit radii as confinement times.

## Build

CUDA Toolkit 12.9 and compatible driver for Maxwell sm_52: `nvcc -O3 -std=c++14 -arch=sm_52 orbit.cu -o orbit.exe`. CPU-only Linux build: `g++ -O3 -x c++ orbit.cu -o orbit`. Run `orbit.exe --n 256` and `orbit.exe --cpu --n 256`; stdout is CSV, stderr contains timing and numerical diagnostics. Use default --n 65536 for full ensemble. Timing includes allocation and transfer for GPU; no claims of speedup without measurement.

## Executed JavaScript checks

12 combinations of normalized magnetic field and velocity angle conserved speed squared (maximum error 3.997e-15); B=0 straight path reached x=40 at 40 normalized time units; diffusion at D=0.08 and t=0.2 gave 0.853859676 vs analytical 0.853923498. Initial mocked browser render and tab navigation passed. Full browser rendering, native compilation and GPU execution remain unverified.

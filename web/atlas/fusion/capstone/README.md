# ATLAS Fusion: required confinement capstone v1.1
Part of the same CIR workbench: https://randosy.github.io/project-atlas/atlas/fusion/#capstone
Guide: https://randosy.github.io/project-atlas/atlas/fusion/guide/capstone/

This independent implementation of the published Bosch–Hale D–T thermal reactivity fit (Nuclear Fusion 32, 1992, 611) computes W/(50+A) and W/A for a grid of temperature and fuel ion density. The introductory v1.0 model and lab book answers remain unchanged. The numerical model is a snapshot: no proof of sustained ignition, real plasma behavior, or electrical output.

Windows (CUDA 12.x supporting sm_52, compatible driver, supported host compiler):
```
nvcc -O3 -std=c++14 -arch=sm_52 atlas_dt_balance.cu -o atlas_dt_balance.exe
atlas_dt_balance.exe --cpu --side 11 > cpu.csv
atlas_dt_balance.exe --side 11 > gpu.csv
python compare_balance.py atlas_dt_balance_reference.csv cpu.csv
python compare_balance.py cpu.csv gpu.csv
atlas_dt_balance.exe --side 100 > grid100.csv
atlas_dt_balance.exe --side 1000 > grid1000.csv
```
Linux CPU-only:
```
g++ -O2 -std=c++14 -x c++ atlas_dt_balance.cu -o atlas_dt_balance
./atlas_dt_balance --cpu --side 11 > cpu.csv
python3 compare_balance.py atlas_dt_balance_reference.csv cpu.csv
```
Grid side N (2–1000) means N² pairs, inclusive ranges 10–20 keV and 0.5–1.0 × 10²⁰ fuel ions/m³. Rows ordered temperature first, then density. Both threshold columns returned for each row. The 11×11 CSV includes density 0.85: 0.5 + 7 × 0.05 = 0.85. Units: T_keV,n_1e20_m3,reactivity_m3_s,stored_MJ,alpha_MW,required_tau_s,no_external_tau_s. 50 MW assisted, 0 MW alpha-only. Full alpha deposition assumed. Compare identical grid sizes, use CSV parser (not exact text equality). Program rechecks all thresholds on CPU; elapsed time includes validation and output, not a GPU-only benchmark. Native CPU verified; M4000 GPU not tested.

Sources: Bosch–Hale DOI 10.1088/0029-5515/32/4/I07; https://github.com/llnl/pyPICfusion/blob/master/_BoschHale_library.py . Reference CSV generated using the separate JS formula used by the workbench.

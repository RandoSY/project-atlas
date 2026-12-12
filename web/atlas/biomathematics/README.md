# ATLAS Predictive BioMathematics Laboratory v0.1

Companion to Circuits to Genomes, Biological Time Machine, and Architectural Economy. Established population-genetic methods, new integration for Atlas; no new biological law or validated prediction of GULO history. The teaching progression is observe → hypothesize → model → predict → validate.

## Run on CPU (Python 3 + NumPy)
From this directory:
```sh
python -m pip install -r requirements.txt
python tests/test_cpu.py
python cpu/biomath.py nucleotide --target ACGT --trials 1000000
python cpu/biomath.py drift --population 50 --trials 50000
python cpu/biomath.py selection --population 50 --trials 50000 --s .02
python cpu/biomath.py gulo --population 50 --trials 50000
python cpu/biomath.py scan --sequence ATGGCCTAA
```

## CUDA (BM01–04)
Use a CUDA toolkit that supports Maxwell sm_52 (e.g. CUDA 12.x with compatible driver and host compiler). On Windows use a Visual Studio developer command prompt and run cuda\build_windows.bat; on Linux run bash cuda/build_linux.sh. From cuda/:
```sh
./biomath nucleotide ACGT 1000000 42
./biomath drift 50 50000 1000 42
./biomath selection 50 50000 1000 42 .02 .5
./biomath gulo 50 50000 1000 42 .02 .04 0
```
On Windows use biomath.exe instead. GPU source is not yet compiled or executed on a physical GPU. CPU and GPU RNGs differ; compare confidence intervals and analytic controls rather than identical counts. Time transfers as well as kernels; report hardware and versions. A Windows display GPU may time out on long kernels; begin with small trials.

## Model
Diploid Wright–Fisher population of N individuals; one mutant copy initially, random mating, constant population, nonoverlapping generations, no additional mutation or migration. Fitnesses of wild-type, heterozygote and mutant homozygote are 1, 1+2hs, 1+2s. GULO toy homozygote effect 2s = benefit − penalty*(1−diet); h=0 default is a recessive loss model. Diet is a normalized hypothetical variable, not a measured intake. This is not a biochemical model or historical estimate. The diffusion formula for h=.5 is approximate; neutral fixation is exactly 1/(2N). Unresolved trajectories give lower/upper censoring bounds, not confidence intervals. BM05 enumerates substitutions without assigning actual fitness effects.

## Evidence
CPU reference implementation passed seven local tests. Recorded sample runs: ACGT 3882 of 1,000,000 vs expected 3906.25; neutral 504 of 50,000 vs selected 1983 of 50,000. GULO sweep: 220,344,502,670,819 fixed out of 50,000 per condition; one unresolved each at first two settings. See examples/results.csv. These results are simulations, not empirical measurements. Independent replication, GPU validation, empirical parameterization and out-of-sample testing remain open.

## Research gate
Before a biological claim, preregister competing hypotheses (relaxed selection versus adaptive loss), curate independent GULO loss events and functional lineages, control for phylogeny, define measurable diet/redox proxies, fit training data and compare predictions to held-out lineages. Retain negative results. See Kimura (1962), On the probability of fixation of mutant genes in a population, Genetics 47:713–719. Human-directed inquiry and AI-assisted modeling and code; independent scientific review pending.

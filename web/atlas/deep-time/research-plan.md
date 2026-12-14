# From Rocks to Genomes — The Deep Time Observatory
**v1.0 · December 14, 2026 · Randall S. Young · AI-assisted inquiry**

## Purpose
Unite geological time, isotope dating, molecular evolution and statistical inference. Ask how far into deep time molecular dating can retain useful precision under model and calibration uncertainty. Place before the existing capstone prelude and CAT492; do not replace either.

## Release boundary
Browser demonstrations are synthetic. Approximate time landmarks are orientation only. No genome-scale run, physical GPU result, independent replication or new scientific finding is claimed.

## First research milestone
Reproduce dos Reis & Yang (2019), [Bayesian Molecular Clock Dating Using Genome-Scale Datasets](https://link.springer.com/protocol/10.1007/978-1-4939-9074-0_10): ten species, 5,614 genes, 2,253,316 first/second codon positions plus 1,126,658 third positions. Obtain original tutorial data and settings via [Yang Lab](https://www.ucl.ac.uk/life-sciences/yang-lab/resources). Preserve original licenses and SHA-256 manifests. Do not substitute synthetic sequences for the benchmark.

1. Record accession versions, topology, orthology, alignment partitions, missingness, fossil ages and calibration density rationale.
2. Install and pin PAML/MCMCTree version. Preserve commands, settings and environment. Reproduce original likelihood approximation and calibration settings before variants.
3. Sample the prior without sequence data. Run at least two independent posterior chains with recorded seeds. Inspect mixing, trace plots, ESS (target at least 200 for important parameters), between-chain agreement and Monte Carlo error. Increase sampling if inadequate.
4. Compare strict, independent-rates and autocorrelated-rates clocks with justified model selection; report median, 95% equal-tailed credible interval and diagnostics for each node.
5. Withhold one fossil calibration at a time; retain enough constraints for identifiable dating. Compare posterior ages with withheld minimum-age/soft-bound evidence, not exact assumed fossil dates. Account for dependence among calibration sources.
6. Vary substitution models, partitions and calibration priors. Record uncertainty and failures; do not choose a preferred result merely because it matches expectations.
7. Extend to mammals, vertebrates, animals, eukaryotes and eventually LUCA only after benchmark acceptance. Ancient duplications and horizontal gene transfer require special treatment. Population coalescence differs from species divergence.
8. Benchmark individual numerical primitives on CPU and CUDA (M4000, compute capability 5.2 if supported by selected CUDA toolkit). Report workload, timings, precision and reproducibility; no claim that MCMCTree is GPU-accelerated.

## Acceptance and publication
Release immutable input checksums, scripts, configuration, seeds, environment, output tables, convergence diagnostics, calibration audit, limitations, and a plain-English account. Distinguish observed sequence/fossil evidence, inferred ages and predictions. Failure to reproduce is a reportable result. Proposed metrics: interval width relative to age, posterior/prior change, withheld-bound compatibility, model sensitivity and computation time. A single fossil is not an independent exact divergence date.

## References
- [ICS chart](https://stratigraphy.org/chart/)
- [dos Reis et al. 2018: clock and calibration strategies](https://pubmed.ncbi.nlm.nih.gov/29342307/)
- [Moody et al. 2024: LUCA](https://www.nature.com/articles/s41559-024-02461-1). Approximately 4.2 Ga, model-dependent, not the origin of life.
- [Yang Lab resources](https://www.ucl.ac.uk/life-sciences/yang-lab/resources)

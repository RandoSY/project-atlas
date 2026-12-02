# Research protocol | v1.0

Question: Is local GC variability in NC_000913.3 greater than expected under uniform random permutation of its GC/AT membership labels?

Statistic: population standard deviation (ddof=0) of GC percentages in complete, disjoint 1000-base windows starting at reference coordinate 0. The final 652 bases are excluded from each statistic, but included in the population from which shuffled positions are drawn. The null retains the exact total GC count and total length. Binary shuffling is equivalent for this statistic to permuting all four bases; it does not preserve separate A/T or C/G identities in the encoded data, nor local motifs, dinucleotide frequencies, coding frames, genes, or evolutionary dependencies.

Primary settings: width=1000, trials=1000, seed=42, one-sided alternative (greater variability). Calculate Monte Carlo p=(1+number of null statistics >= observed)/(1+trials). Minimum attainable p=1/1001; zero exceedances does not establish zero probability. Other widths are exploratory and require multiple-comparison treatment if used inferentially.

Optimized CPU sampler: with N remaining positions and K remaining GC labels, the GC count in a width-W window is Hypergeom(N,K,W). After each draw X, update N-=W and K-=X. This samples the exact joint distribution of disjoint window counts, including the unused tail, without materializing a shuffled genome. Trial states are independent; vectorize across trials. Accumulate sum and sum of squares of window counts; use population variance. RNG streams differ across NumPy and CuPy; exact random outcomes are not expected to match, only the observed profile and null distributions.

Timing: warm-up, input transfer, reference validation and plotting excluded; output retrieval excluded from shuffle timing; progress prints and device synchronization included. Run same width/seed/trials at least three times per backend; compare median elapsed_seconds for shuffle CPU/GPU. Separate algorithmic ratio = CPU shuffle / CPU hypergeom. Record CPU model, GPU model, power settings, versions and available VRAM. No claimed speedup until measured. GPU uses serial trials with GPU parallelism inside each trial, not all trials simultaneously. The optimized sampler is CPU only.

Interpretation: rejection identifies nonuniform spatial arrangement relative to a deliberately simple null. It does not identify genes, prove horizontal transfer, establish functional conservation or test regulatory coordination. Follow-up: annotate regions, compare matched genomic features and more realistic nulls, then study orthologous sequences and measured enhancer activity. H3-M requires independently defined regulatory relationships, adequate controls and uncertainty estimates; a sequence/activity result is not itself evidence of conserved coordination.

Sources:
- https://www.ncbi.nlm.nih.gov/nuccore/NC_000913.3/
- https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE113978 (future research, not analyzed here)

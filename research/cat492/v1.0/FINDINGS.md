# A rare human CAT p.His492Arg observation and the limits of a reverse-substitution model

Exploratory research note 01 · 13 December 2026 · Randall S. Young · AI-assisted draft

## Question and result

Is the computational H492R change observed as a coding variant in a modern population resource? Yes. In the [gnomAD v4.1](https://gnomad.broadinstitute.org/news/2024-04-gnomad-v4-1/) exome site release, GRCh38 chr11:34470998 A>G has identifier rs1435601633, FILTER PASS, AC 2, AN 1,461,880, AF 1.36810 × 10⁻⁶ and nhomalt 0. This is about 1.37 alternate copies per million called copies in that dataset. No genome-site row was observed at this coordinate. We did not treat an absent row as evidence of zero alleles or pool denominators.

## Cross-check

The exome annotation reports ENST00000241052.5:c.1475A>G and ENSP00000241052.4:p.His492Arg, with MANE transcript NM_001752.4. [Ensembl VEP](https://rest.ensembl.org/vep/human/region/11:34470998-34470998:1/G?content-type=application/json) confirms H/R at 492 and CAC to CGC. This checks interpretation of the same site, not independent observations of carriers. [CDS mapping](https://rest.ensembl.org/map/cds/ENST00000241052/1474..1476?content-type=application/json) spans GRCh38 chr11:34470997–34470999. The older GRCh37 middle position is 34492545. Both use one-based forward-strand coordinates. Tabix retrieval brackets the site in both files before filtering a ±25-base window.

## Decision log

- Historical inference. Six modern references imply R to H by parsimony. Site 522 stays unresolved. The 2010 El Sidrón record rules out priority for the Neanderthal observation.
- Electrostatics. The first charge assignment used erroneous acid baselines. It was discarded. Each corrected input was checked against summed group charges. The 12 totals agree to 0.0001 e. At pH 7.4 the four grid/orientation results span +48.12 to +48.94 mV in the chosen patch. These are related calculations, not biological replicates.
- Population evidence. Replace any assertion of universal human H with a statement about a reference residue and a rare recorded exception. Recurrence, ancient retention, population frequency, phenotype and fitness cannot be resolved here.

## Toward peer review

The rare variant is catalogued, not newly discovered. A defensible next analysis would specify the primary surface metric before testing independent structures and alternative ionization assumptions. Compare the structure-aware curve against a simple free amino acid charge model. Require independent verification of rare calls, multiple-species ancestral estimates, and direct functional evidence before suggesting an adaptive consequence. The charge shift alone does not establish any change in turnover, stability or health.

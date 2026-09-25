# iKISS 3.0.0

Two new modules, a report rewritten as a quarto book, k-mer statistics that were not there before,
and outliers selected with one correction over the whole set of k-mers.

**This is a major version**: the outliers it finds are not exactly those of 2.1.0, the output
directories were renumbered and `REPORT/` was reorganised. Your configuration file, on the other
hand, keeps working: every new parameter has a default.

Update the package, the container and the test data — the recipe and the data test both changed:

```bash
pip install -U ikiss
ikiss install --mode local --env apptainer   # or --mode slurm
ikiss test_install -d TEST
```

## What changes for a run you already have

* **The output directories shifted by one** from the outliers on: `11.OUTLIERS_*` → `10.`,
  `12.ASSEMBLY_OUTLIERS_*` → `11.`, … `17.MATRIX_AND_ANNOTATION` → `16.`. The two directories of
  the k-mer positions (`9.KMERPOSITION`, `10.MERGE_KMERPOSITION`) are gone, the positions are read
  from the outliers' bam. Scripts pointing at these paths must follow.
* **`REPORT/` is reorganised**: `BOOK/` (the quarto project and the rendered report),
  `MANIPULATION/` (the pages you run yourself), `IPYNB/`, `LOGS/`. The report opens at
  `REPORT/ikiss_report.html`.
* **PCADAPT and LFMM outliers are selected with one multiple-testing correction over all the
  k-mers**, not segment by segment. The outliers of 3.0.0 are not those of 2.1.0; they are the
  ones the correction supports.
* **The QQ plot of LFMM was wrong** and is worth looking at again: the p-values were paired with
  the quantiles of the uniform distribution in the order of the k-mers, without being sorted, and
  every phenotype was flattened into the same cloud. It drew horizontal bands. Both the QQ plot
  and the per-segment manhattan now hold one panel per phenotype, sorted inside each.
* Your 2.1.0 configuration file runs as is. To use the new modules, add `SEX_DETECTION` /
  `GENOME_OFFSET` to `WORKFLOW` and their `PARAMS` block — `ikiss test_install` writes a
  configuration file with all of them.

## New modules

**Sex detection** (`WORKFLOW/SEX_DETECTION`, outputs in `17.SEX_DETECTION`). From a sex column of
the phenotype file, LFMM gives the k-mers associated with it; each one is classified MALE, FEMALE
or NONE on its frequency in each sex (`MIN_FREQ`/`MAX_FREQ`), the contigs assembled from the LFMM
outliers are tagged the same way, and — when `INTERSECT` and `MAPPING_CONTIGS` are on — the tagged
contigs are annotated with the genes they fall in, per sex. Needs LFMM and ASSEMBLY_KMERS.

**Genomic offset** (`WORKFLOW/GENOME_OFFSET`, outputs in `18.GENOME_OFFSET`). How far each sample
is from the genotype/climate association it has today, once the climate has changed, with
`LEA::genetic.offset` on the LFMM outliers. One directory per climate scenario, listed in a
manifest (`CLIMATE_FILE`), plus `genome_offset_all_models.tsv` which puts the scenarios side by
side.

## The report

`REPORT/ikiss_report.html` is a quarto book: the reads with a quality control (Q20, Q30 and GC per
file), the k-mers, one page per activated module, the annotation statistics, the resources of the
run, the workflow graph and the versions of the tools. In the PCADAPT, LFMM and sNMF pages the
plots are grouped in one section per k-mer segment.

The manhattan plots were added on they are in the PCADAPT and LFMM pages,
after the annotation of the outliers and after the annotation of the contigs, for the first two
p-value columns.

Four pages are **yours to re-run**, written with the paths of your run already filled in, in
`REPORT/MANIPULATION/`: recompute the Jaccard another way, explore the sNMF results at any K,
redraw the genome offset plots, or draw the manhattan of *every* phenotype and component on the
sequences you choose. `quarto preview <page>.qmd` to work on one, or render them all at once:

```bash
ikiss run -c <your config> --cores 4 render_manipulation
```

## K-mer statistics

* **How the k-mers are shared**: every k-mer of the study, how many are left after the filters
  (which is what the methods analyse), the soft-core and the shell — exact expectations computed
  from the sharing histogram kmersGWAS already wrote, with no extra pass over the data.
  `PARAMS/KMERS_MODULE/SOFT_CORE` (0.95) sets the soft-core threshold, and the whole histogram,
  core and cloud included, is in `kmers_sharing.tsv`. The growth of the pangenome with more
  samples is drawn next to it.
* **How alike the samples of a group are**: the mean Jaccard similarity between the presence
  patterns of pairs of k-mers, inside each group of `SAMPLES_FILE`. Counting the presence patterns
  instead of the pairs turns a big-memory job into a second. A study with a single declared group
  has nothing to compare, so the section is left out of the report.
* Both are written as `.tsv` in `2.KMERS_TABLE/`, so the numbers are usable outside the report.

## Time and memory of every step

Snakemake writes a benchmark for every job in `BENCHMARK/<rule>/`. The **Resources** page
summarises them, one line per rule, and `BENCHMARK/benchmark_summary.tsv` keeps the raw seconds
and MB — which is what sizing a profile asks for.

## Reproducibility and disk

* Every random draw uses a fixed seed: two runs on the same data analyse the same k-mer segments.
* The KMC databases are removed as soon as the strand file is written, and the intermediate bams
  are no longer kept.

## Fixes

* the figures follow the data instead of a fixed size: the phenotype PCA (its heatmap of the
  loadings was declared 52 inches), and the bar charts of the reads and of the k-mers per sample,
  which left 20 pixels per sample on 264 of them;
* the phenotype PCA no longer assumes two columns to skip, is guarded against the pairplot that
  timed out on nineteen bioclim variables, and ends with a biplot of the variables;
* `get_pca_from_phenotype` logged only its first command, so a failed notebook left `LOGS/` empty;
* a warning printed on stdout by an executor plugin ended up inside `dag.dot` and stopped the
  whole report;
* the per-sample k-mer counts are read by label, not by position;
* `stats_intersect.py` writes where the Snakefile expects it;
* `REPORT/ikiss_report.html` is a relative link: a run copied elsewhere still opens.

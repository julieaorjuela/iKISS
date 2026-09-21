# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

iKISS (Kmer Inference Selection and Structure) is a reference-free Snakemake pipeline that finds k-mers under selection (PCADAPT, LFMM), looks at population structure (sNMF), and can map, assemble and annotate the outlier k-mers. It is packaged as a Python CLI (`ikiss`) built on top of **snakecdysis** (pinned to `2.0.1`), which provides the `install`, `test_install`, `run`, `edit_profile` and related subcommands.

The work plan for the current `refactor` branch is in `cahier_charges.md` (in French). Read it before starting refactor work. Rules from it:
- **Commit, never push.** Since 2026-09-18 Claude may commit on the `refactor` branch (one commit per validated step, excluding `ikiss/install_files/tools_path.yaml`); pushing stays with the user.
- Keep the existing variables and rules where possible instead of adding new ones.
- New or changed scripts in `snakemake_scripts/` must have a CLI (`argparse` in Python, `optparse` in R) so they can run outside Snakemake. Call them from a `shell:` block with CLI flags, not from `script:` with the `snakemake.input/output` object. **Exception:** the report scripts (`report.py`, `generate_tools.py`, `get_versions.py`) keep `script:` and the `snakemake` object, because they are never run outside Snakemake.
- The design decisions for the whole refactor are in the "Décisions de conception" section at the end of `cahier_charges.md`. Follow them rather than the original wording above that section.

## Commands

```bash
pip install -e .                    # version comes from git tags via setuptools_scm
ikiss install --mode local --env apptainer   # or --mode slurm; downloads the .sif to ikiss/containers/
ikiss test_install -d TEST          # downloads DATATEST and writes TEST/data_test_config.yaml
ikiss run -c TEST/data_test_config.yaml --cores 8 --apptainer-args "--bind /data,/home"
ikiss run -c TEST/data_test_config.yaml --dry-run   # extra args are passed to snakemake
ikiss edit_profile                  # edit the Snakemake profile (executor, resources, threads)
cd docs && make html                # Sphinx docs; needs `pip install -e .[docs]`
```

There is no unit test suite. The only test is an end-to-end run on the DATATEST dataset (`ikiss test_install` followed by `ikiss run`). GitLab CI (`.gitlab-ci.yml`) runs that test only when a commit message starts with `RUN_TEST:`, a tag matches `v*rc`, the pipeline is started manually, or the commit is part of a merge request. It runs the install stage when a commit message starts with `RUN_INSTALL:`.

The version is the git tag, read by `setuptools_scm`; no file of the code declares it. Releases are
made with `python-semantic-release` (`[tool.semantic_release]` of `pyproject.toml`, from `master`
only), which deduces the number from the conventional commit messages, stamps `codemeta.json`,
writes `CHANGELOG.md`, tags and builds; PyPI is then fed with twine. `docs/source/release.rst` is
the checklist, including the container that has to be uploaded to `itrop.ird.fr` before the tag.

Always pass `--apptainer-args "--bind /data,/home"` when the output directory and the iKISS sources
are not under the same tree: Snakemake runs every containerised job with `singularity exec --home
$(pwd)`, so with a working directory outside `/home` the scripts of `snakemake_scripts/` and the
report templates are invisible in the container (a `script:` rule then fails with
`FileNotFoundError` on a path that does exist on the host).

Other arguments given to `ikiss run` are passed through to Snakemake (for example `--rerun-incomplete`, `--nolock`, `--set-threads rule=N`, `--forcerun rule`). There is no `run_local` command in the current snakecdysis; the executor (local or slurm) comes from the profile (`~/.config/ikiss-snake8/config.yaml`). The `code` rerun trigger only tracks the shell command, not the content of the R/Python scripts it calls, so editing a script does not relaunch its rule: use `--forcerun`.

The container path comes from `tools_path.yaml` in the active profile directory (`~/.config/ikiss-snake8/tools_path.yaml`) when that file exists; `ikiss/install_files/tools_path.yaml` is only a fallback. `~/.config/ikiss/` is left over from an older version and is not read. The local test dataset is in `/data/IKISS_TEST/TEST` (`data_test_config.yaml`, `DATATEST/`).

## Architecture

- `ikiss/__init__.py` builds `dico_tool` (paths to the Snakefile, `snakemake_scripts/` and the container/datatest URLs). `main.py` passes it to `snakecdysis.main_wrapper`, which creates the CLI.
- `ikiss/module.py`: `IKISS(SnakEcdysis)` is created at the top of the `Snakefile`. It validates the config: it checks that the `WORKFLOW` flags are consistent with each other, that FASTQ sample names match `SAMPLES_FILE` and `PHENOTYPE_FILE`, and that `PARAMS` values are integers where required. It then exposes `tools_activated`, `method` (PCADAPT/LFMM), `diversity_method` (SNMF), `samples`, `phenotype` and `fastq_files_ext`, and writes `config_corrected.yaml` to the output directory. Put new config validation here.
- `ikiss/global_variables.py`: allowed extensions, methods and mapping modes, plus download URLs.
- `ikiss/Snakefile` (single file, about 2000 lines): the workflow. Outputs go into numbered directories under `DATA/OUTPUT` numbered from `0.FASTQ_STATS` to `16.MATRIX_AND_ANNOTATION` with no gap (parallel steps share a number: `6.PCADAPT`, `6.LFMM`, `6.SNMF`, `6.LFMM_PHENO`), plus `LOGS/`, `BENCHMARK/`, `REPORT/`; renumber the whole series rather than leaving a hole when a step disappears.
  - Main flow: KMC counting per sample → kmersGWAS table → **checkpoint `kmers_table_to_bed`** (several PLINK bed files) → **checkpoint `split_bed`** (k-mer segments in `5.RANGES/{bed}/{segment}.txt`) → PCADAPT/LFMM/sNMF run on each segment (R scripts) → `merge_method` → optional mapping (bwa-aln or bwa-mem2), assembly of outliers (mergetags), and bedtools intersect with the GFF → Quarto report.
  - Aggregating functions such as `aggregate_segments` and `aggregate_segments_snmf` resolve the two nested checkpoints with `glob`. A third checkpoint, `extract_fasta_after_intersect_all_kmers`, is used in the path with no method.
  - `output_final()` builds the target set from the `WORKFLOW` flags. The `final` rule only asks for the Quarto report `REPORT/QMD/ikiss_report/index.html`.
  - Each rule declares both `container: tools_config['APPTAINER']['TOOLS']` and `envmodules: tools_config["ENV-MODULES"][...]`, so it can run with either deployment method. Keep both when you add a rule.
  - Every random draw uses `RANDOM_SEED` from `global_variables.py`: the k-mer shuffle in `split_bed.py`, and `drawn_segments()`, a seeded permutation of all `(bed, segment)` pairs computed after the checkpoints. PCADAPT/LFMM plot the first `NB_PLOTS` segments of that permutation, and sNMF runs on the first `SNMF/NB_PLOTS` of them. Never draw at Snakefile parse time: the checkpoint outputs don't exist yet, and a draw that changes between launches changes `params` and reruns jobs.
  - `pcadapt.R` and `lfmm.R` only write per-segment p-values. `merge_method.R` selects the outliers with one multiple-testing correction over all k-mers (PCADAPT: the global `pvalue`; LFMM: each phenotype column), and writes `merged_{method}_outliers.csv` plus `merged_{method}_outliers.fasta.gz` (header `>{bedname}_{sequence}`).
- Sex detection (`WORKFLOW/SEX_DETECTION`, outputs in `17.SEX_DETECTION`) needs LFMM and ASSEMBLY_KMERS. The sex is a column of `PHENOTYPE_FILE` (`PARAMS/SEX_DETECTION/COLUMN`, values `MALE`/`FEMALE`): `pca_from_phenotype.py -e` keeps it out of the phenotype PCA and adds it back next to the components, so LFMM tests it like any phenotype. `sex_pvalues.R` then corrects that column of `merged_LFMM_pvalues.csv` over all the kmers (with `PARAMS/LFMM/CORRECTION`/`ALPHA`), `filter_kmers` reads their presence/absence from the kmers table, `sex_kmers.py` classifies them MALE/FEMALE/NONE with `MIN_FREQ`/`MAX_FREQ`, and `sex_contigs.py` counts the kmers of each sex carried by the contigs of `11.ASSEMBLY_OUTLIERS_LFMM`. A run where LFMM finds no kmer for the sex column writes empty files rather than failing (that is what DATATEST does: its `group` column is the population structure LFMM corrects for).
- Genome offset (`WORKFLOW/GENOME_OFFSET`, outputs in `18.GENOME_OFFSET`) needs LFMM and is independent of the sex detection. `PARAMS/GENOME_OFFSET/CLIMATE_FILE` is a manifest (tab separated: `model`, `reference`, `past`, `future`; paths that are not absolute are read next to the manifest), read by `module.py` into `ikiss_obj.climate_models`, which gives the `{model}` wildcard: one `genome_offset` job per model, then `genome_offset_models` writes `genome_offset_all_models.tsv`. `genome_offset.R` builds the genotype matrix from the LFMM outliers (`BEDMatrix` on each `3.TABLE2BED/{bedname}.bed`, columns picked by k-mer sequence), runs the PCA of the reference climate, projects the past and the future into it and calls `LEA::genetic.offset` (reference → future, `PARAMS/GENOME_OFFSET/K` latent factors). The past climate is only used for the comparison plots, and the map extent comes from the coordinates of the samples.
- `ikiss/install_files/`: `configfile.yaml` (template user config with `DATA` / `WORKFLOW` / `PARAMS`), `config.yaml` (Snakemake profile template; placeholders `EXECUTOR`, `DEPLOYMENT`, `PARTITION` are filled in at install) and `tools_path.yaml` (container path and env-module names). The local `tools_path.yaml` contains a machine-specific absolute path; do not commit that change.
- `ikiss/snakemake_scripts/`: helper Python and R scripts (`pcadapt.R`, `lfmm.R`, `snmf.R`, `merge_method.R`, `outliers_and_position.py`, `stats_intersect.py`, …) and `report_template/` (Quarto book: `_quarto.yml`, `index.qmd`, `references.bib`). The report rules copy the template into `REPORT/QMD`, convert the generated notebooks with `quarto convert`, and render the result with `quarto render`.
  - `report_template/manhattan.qmd` (a chapter of the book) and `report_template/snmf_manipulation.qmd` (not a chapter, for the user only) are templates: `report.py` replaces their single `IKISS_PARAMETERS` line with the paths of the run and writes the result in `REPORT/QMD/`, where the user can edit it and `quarto render` it again. Declare a new template as an input of `report_ikiss` (through `output_final`) so that editing it rebuilds the report.
  - The Manhattan chapter draws one plot per LFMM phenotype and per PCADAPT component from `outliers_with_position.csv`, on the sequences of `PARAMS/MAPPING_KMERS/PLOT_CHROMOSOMES`; when that list is empty it takes every sequence of the reference, or the `MAX_CONTIGS_REPORT` (100) longest ones. Names absent from the reference are only a note in the report, not an error. With `PARAMS/ASSEMBLY_KMERS/MANHATTAN_CONTIGS`, the rule `contigs_position` (`contigs_and_position.py`) writes `contigs_with_position.tsv` and the page adds a plot of the contigs, the height of a point being the number of outlier k-mers mergeTags merged into it.
  - `embed_plots` copies the plots into `REPORT/QMD/plots/` inside a `::: {layout-ncol=2}` div, which is what keeps them small; `embed_plots_by_segment` makes one `###` section per drawn segment for PCADAPT/LFMM/sNMF, so the page menu says which segment is shown.
  - `intersect_cells` writes the two annotation sections of the PCADAPT and LFMM pages from a `nb_feature_by_gene_filter.csv` of `14.STATS_INTERSECT` (the unfiltered table is read next to it): the counts, the `MAX_GENES_REPORT` genes carrying the most kmers or contigs, their distribution, the same by sequence of the reference when there are several, and the table. The keys of `snakemake.input` come from `output_final`: the stats of the outliers are `stats_by_method`, not `stats_outliers`.
- `ikiss/containers/`: `apptainer.ikiss_tools.def` builds the tools image (the `.sif` every rule runs in). Add any missing report or tool dependencies there. The recipe ends with a check that every required R package loads, so a failed install stops the build. `Dockerfile` is only the GitLab CI base image (Apptainer + Python to `pip install ikiss`), not a tools image.
- `docs/source/`: the Sphinx documentation (`cd docs && make html`, output in `docs/build/html`). One page per module in `modules.rst`; `section.rst` lists the `WORKFLOW` flags, `output.rst` the output tree and the report, `rules.rst` the rules. Keep them in step with `configfile.yaml` when a parameter changes. The tables are RST grid tables: every line of a table must be exactly as wide as its `+---+` border, otherwise the build fails with "Malformed table".
- `ikiss/notebooks/`: documents for users, outside the workflow. `extract_clima.qmd` is a **pre-run** tool (pure R, `geodata::worldclim_global`) that turns a table of coordinates into a climatic `PHENOTYPE_FILE`. `examples/datatest/` holds the `.qmd` of a datatest run that a user can render again to redo the plots with other parameters (`manhattan`, `snmf_manipulation`, `pcadapt`, `lfmm`, `sex`, `genome_offset`), one directory per dataset. The pages that only show the reads, the kmer counts or the tool versions are not copied there. Refresh them when those pages change.

Input formats: the samples file must have a tab-separated header `accession_id\tgroup`, and the phenotype file must have a first column named `accession_id`. FASTQ files must be named `{sample}_R1{ext}` and, when paired, `{sample}_R2{ext}`, and every FASTQ file must use the same extension.

# Pages you can run again yourself

iKISS writes every page of its report as a quarto document in `REPORT/QMD/` of the output
directory, next to the results it reads. The ones kept here are those worth opening again: they
hold the code that draws the plots and reads the tables, so you can change the parameters, the
colours or the selection and render them again with `quarto render <page>.qmd`, **without running
the workflow a second time**.

The pages that only show the reads, the kmer counts or the versions of the tools are not copied
here: they belong to the report, there is nothing to adapt in them.

- `datatest/` — the pages of a run of the iKISS datatest with every module activated
  (`ikiss test_install` then `ikiss run`).

One directory per dataset, so the pages of a real analysis can be added next to the ones of the
datatest.

## What each file is

| File | Written by | What you can change |
|---|---|---|
| `manhattan.qmd` | `report_template/manhattan.qmd` | the sequences drawn, the figure size, the colours and the point size of the manhattan plots of the outlier kmers and of the contigs |
| `snmf_manipulation.qmd` | `report_template/snmf_manipulation.qmd` | reloads the snmf project with `LEA::load.snmfProject`: choose K, order and colour the samples, export the barplots, and compute the jaccard similarity of the clusters sNMF finds at each K |
| `jaccard_manipulation.qmd` | `report_template/jaccard_manipulation.qmd` | reads the presence/absence of the kmers in the bed files: group the samples another way, keep the kmers the group does not carry, restrict the index to the outliers of a method, compare the samples two by two and draw their tree |
| `pcadapt.qmd` | `report.py` | the tables and the plots of the pcadapt chapter, segment by segment |
| `lfmm.qmd` | `report.py` | the same for LFMM, with the PCA of the phenotype |
| `sex.qmd` | `report.py` | the classes of the sex kmers, the M1 vs F1 scatter and the contigs carrying them |
| `genome_offset.qmd` | `report.py` | the offsets of the climate scenarios side by side and the plots of each of them |

`manhattan.qmd`, `snmf_manipulation.qmd` and `jaccard_manipulation.qmd` are templates: iKISS
replaces one line of them with the paths of the run, everything else is yours to edit.

## A word on the paths

The paths inside these files are the ones of the run they come from. To render a page again, start
from the copy iKISS wrote in your own `REPORT/QMD/`, not from the example: the example says what
the page contains, your copy points at your data.

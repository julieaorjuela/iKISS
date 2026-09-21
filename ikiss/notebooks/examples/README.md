# Examples of the pages iKISS writes

Every page of the iKISS report is a quarto document written by the workflow in `REPORT/QMD/` of
the output directory, next to the results it reads. The files here are copies of those documents,
kept as examples: they show what iKISS produces without having to run it, and they are a starting
point if you want to change a page and render it again.

- `datatest/` — the run of the iKISS datatest, with every module activated
  (`ikiss test_install` then `ikiss run`).

One directory per dataset, so the pages of a real analysis can be added next to the ones of the
datatest.

## What each file is

| File | Written by | Content |
|---|---|---|
| `reads.qmd` | `report.py` | statistics of the fastq files and the reads of every sample |
| `kmers_info.qmd` | `report.py` | the kmers counted per sample and the kmers table split into bed files |
| `snmf.qmd` | `report.py` | the cross-entropy and the ancestry proportions of the drawn segments |
| `pcadapt.qmd` | `report.py` | pcadapt plots per segment, outliers, mapping, assembly and annotation |
| `lfmm.qmd` | `report.py` | the same for LFMM, plus the PCA of the phenotype |
| `manhattan.qmd` | `report_template/manhattan.qmd` | position of the outlier kmers (and of the contigs) on the reference |
| `sex.qmd` | `report.py` | the kmers of each sex and the contigs carrying them |
| `genome_offset.qmd` | `report.py` | the genomic offset of the samples, for each climate scenario |
| `about_workflow.qmd` | `generate_tools.py` | versions of the tools, rulegraph and configuration of the run |
| `snmf_manipulation.qmd` | `report_template/snmf_manipulation.qmd` | template to reload the snmf project and choose K yourself |

`manhattan.qmd` and `snmf_manipulation.qmd` are templates: iKISS fills the paths of the run into
them, and they are meant to be edited and rendered again (`quarto render manhattan.qmd`). The
others are converted from the notebooks iKISS generates.

## A word on the paths

The paths inside these files are the ones of the run they come from. To render a page again, take
the copy iKISS wrote in your own `REPORT/QMD/`, not the example.

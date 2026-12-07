Kmers module
==============

KMERS_GWAS module decompose reads into kmers and create a binary table of presence/absence of kmers. This table can be filter to use only most informative kmers into the populations. PLINK format outfile are obtained in this module.

.. code-block:: yaml

   PARAMS:
      KMERS_MODULE:
         KMER_SIZE : 31
         MAC : 2
         P : 0.2
         MAF : 0.05
         SOFT_CORE : 0.95 # share of the samples a kmer is carried by to be soft-core
         SHARING_BY_GROUP : true # the same sharing, group by group
         B : 1000000 # nb kmers in each bed file
         SPLIT_LIST_SIZE : 100000
         MIN_LIST_SIZE : 50000
         SAMPLES_FILE: "samples.txt"


+---------------------+------------------------------------------------+----------------+
| Type                | Description                                    | Default Value  |
+=====================+================================================+================+
| KMER_SIZE           | Length of kmers (should be between 15-31)      |        31      |
+---------------------+------------------------------------------------+----------------+
| MAC                 | Minor allele count (min allowed appearance     |   2            |
|                     | of a kmer)                                     |                |
+---------------------+------------------------------------------------+----------------+
| P                   | Minimum percent of appearance in each strand   |     0.2        |
|                     | form                                           |                |
+---------------------+------------------------------------------------+----------------+
| MAF                 | Minimum allele frequency                       |    0.05        |
+---------------------+------------------------------------------------+----------------+
| SOFT_CORE           | Share of the samples a kmer is carried by to   |    0.95        |
|                     | be counted as soft-core in the report          |                |
+---------------------+------------------------------------------------+----------------+
| SHARING_BY_GROUP    | Sharing and pangenome curve of every group of  |    false       |
|                     | SAMPLES_FILE (needs two groups of MAC samples) |                |
+---------------------+------------------------------------------------+----------------+
| B                   | Number of kmers in each bed file               |   1000000      |
+---------------------+------------------------------------------------+----------------+
| SPLIT_LIST_SIZE     | Number of kmers by bed file                    |   100000       |
+---------------------+------------------------------------------------+----------------+
| MIN_LIST_SIZE       | Minimal number of kmers allowed in the         |    50000       |
|                     | smaller bed file after splitting               |                |
+---------------------+------------------------------------------------+----------------+


.. note::

    **SAMPLES_FILE** is tabulated and its header is ``accession_id`` then ``group``. The group is
    a label of your own and can be anything -- a letter, the name of a population: iKISS numbers the
    groups before handing the file to ``kmers_table_to_bed``, which reads that column as a number,
    and writes the numbering in ``LOGS/3.TABLE2BED/TABLE2BED.o``. The labels themselves are what
    the report, the Jaccard groups and the plots use.

.. note::

    if you active `KMERS_MODULE` and no active `PCADAPT` and `LFMM`, iKISS calculate occurrences of presence and absence of kmers into the populations using the whole of kmers and groups given by user into the SAMPLES_FILE. If `MAPPING` and `INTERSECT` are also activated you can check occurrences found into chosen features (genes). Check the 'go away in global mode' section.

How the kmers are shared
------------------------

``list_kmers_found_in_multiple_samples`` writes, next to the table, how many kmers are carried by
1, 2 ... N samples (``2.KMERS_TABLE/kmers_to_use.shareness``). The rule ``kmers_stats`` turns it
into the **How the kmers are shared** section of the report and into three files of
``2.KMERS_TABLE``: ``kmers_by_sample.tsv``, ``kmers_sharing.tsv`` and ``kmers_pangenome.tsv``.

The table of the report is read from the top down:

* **all of them**, every distinct kmer of the study;
* **used after the filters (MAC, P, MAF)**, the ones that reached the bed files of
  ``3.TABLE2BED``, which is what PCADAPT, LFMM and sNMF analyse;
* **soft-core**, carried by **SOFT_CORE** of the samples or more (0.95 by default), the core
  included. With a handful of samples a percentage says nothing, so the threshold never goes over
  N-1: one sample missing is usually a matter of coverage. Those kmers are **not** in the analysed
  set: ``kmers_table_to_bed`` asks the MAC of *both* alleles, so a kmer carried by almost every
  sample separates them no better than one carried by almost none;
* **shell**, carried by more samples than **MAC** and fewer than the soft-core.

The whole histogram, the core and the cloud (the kmers of a single sample) included, is in
``kmers_sharing.tsv``.

``kmers_pangenome.tsv`` says how many kmers *m* samples would hold, and how many all of them would
share, for *m* from 1 to N. Both are exact expectations over every subset of *m* samples, computed
from the histogram alone: no subset is drawn and no matrix is read. If the first curve is still
climbing at N, more samples would still bring new kmers.

.. note::

    The kmers seen in a **single** sample never reach the table: that is what **MAC** is for. Their
    number is recovered by difference, from the counts in the logs of ``kmers_gwas_per_sample``
    minus what the histogram accounts for. That subtraction is only a number of kmers when **MAC**
    is 2; with a larger MAC the cloud, and the total number of distinct kmers, are left out of the
    report, and the page says so.

.. warning::

    A kmer is *present* when it was **seen**. A sample sequenced deeper carries more kmers, and
    with RNA-seq a kmer that is absent may simply not be expressed. Read these counts next to the
    number of reads of every sample, on the reads page of the report.

Inside each group
~~~~~~~~~~~~~~~~~

With **SHARING_BY_GROUP** set to ``true``, the rule ``kmers_to_use_by_group`` runs
``list_kmers_found_in_multiple_samples`` again on the samples of each group of **SAMPLES_FILE**
(``2.KMERS_TABLE/groups/<group>/``), and ``kmers_sharing_by_group`` writes
``kmers_sharing_by_group.tsv`` and ``kmers_pangenome_by_group.tsv``, with a ``group`` column. The
report draws the pangenome and core curves of every group on the same axes. The kmers are not
counted again: the per-sample files are reused, so the cost is about one more ``kmers_to_use``.

A group is filtered on its own samples (**MAC**, **P**): it is not a slice of the whole run, and
the groups do not add up to it. A group with fewer than **MAC** samples is left out, and nothing
runs with fewer than two groups left; ``samples_summary.yaml`` lists the groups kept and the ones
left out. The parameter is ``false`` when it is missing from the configuration.

How alike the samples of a group are
------------------------------------

The same rule computes, inside every group of **SAMPLES_FILE**, the mean Jaccard similarity
between the presence patterns of pairs of kmers, the samples of the group being the binary
features: a group whose samples carry the same kmers gives patterns that look alike and an index
close to 1, a diverse group scatters them and the index drops. It is a distance between the
samples of a group that needs no reference at all. The results are in
``2.KMERS_TABLE/kmers_jaccard.tsv``, with the distribution the report draws its boxes from in
``kmers_jaccard_pairs.tsv``.

Two things decide what the index means:

* it is computed on the kmers of ``3.TABLE2BED``, which are the kmers that **vary** between the
  samples: ``kmers_table_to_bed`` asks the MAC of both alleles, so a kmer carried by everybody, or
  by all but one, is not in the bed files. A kmer present everywhere has the same pattern as every
  other one and would only push the index towards 1;
* the kmers **no sample of the group carries** are left out. Their Jaccard is 0 against every kmer
  the group does carry, so keeping them would make the index measure what the group lacks rather
  than how alike its samples are.

A group with a single sample is skipped: there is no pair of samples to compare. A study whose
samples are all in the same group has nothing to compare either, so the section is left out of the
report; ``kmers_jaccard.tsv`` still holds the index of that single group.

The groups of **SAMPLES_FILE** are the ones *you* declared. When **SNMF** is activated, the
clusters sNMF finds are the ones the kmers support: ``REPORT/MANIPULATION/snmf_manipulation.qmd`` assigns
every sample to the ancestry that dominates it and computes the same index on those clusters, at
the K of your choice and at every K of the run. It calls ``kmers_jaccard.py`` itself, so the
numbers are comparable with the ones of the report.

iKISS writes ``REPORT/MANIPULATION/jaccard_manipulation.qmd`` next to the report, with the paths of the run
already filled in, to compute all of this again **without running the workflow**: the
presence/absence of every kmer is in the bed files and reading them takes a second. It groups the
samples another way, keeps the kmers the group does not carry (which is what the index of a matrix
given to ``pairwise_distances`` would do), restricts the index to the outliers of PCADAPT or LFMM,
and compares the samples two by two with a heatmap and a tree.

.. note::

    With n samples in a group there are at most 2\ :sup:`n` presence patterns, so the pairs of
    kmers are counted through the patterns and not one by one: the whole run takes a second
    instead of a night on a big-memory node. Over 4096 distinct patterns in a group the pairs are
    drawn at random instead (with the seed of the workflow) and the report says the value is
    estimated.

.. note::

    Every sample is counted twice by KMC [canonical kmers, then all of them], and
    ``kmers_add_strand_information`` merges the two into ``1.KMERS_MODULE/<sample>/<sample>_kmers_with_strand``.
    The two KMC databases (``<sample>_kmc3_canon.*`` and ``<sample>_kmc3_all.*``) are removed as
    soon as that file is written: they are read by nothing else, and they are by far the biggest
    files of the step. Only ``<sample>_kmers_with_strand`` is needed afterwards, by
    ``list_kmers_found_in_multiple_samples`` and ``build_kmers_table``.

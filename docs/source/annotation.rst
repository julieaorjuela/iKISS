ANNOTATION
==========

Everything the workflow knows about an outlier kmer, or about a contig assembled from the
outliers, gathered in **one line each**. It is not a module you switch on: there is no
``WORKFLOW/ANNOTATION``, because the annotation is a consequence of what you already asked for.

Two rules write it, one per kind of element:

* ``merge_annotations_from_outlier_kmers``, one job per method;
* ``merge_annotations_from_contigs``, one job per method.

They run as soon as a method (**PCADAPT** or **LFMM**) is on and at least one source has a word to
say — **INTERSECT**, **DIAMOND** or **SEX_DETECTION** — the contigs also needing
**ASSEMBLY_KMERS**. With none of the three the table would hold the position and nothing else,
that is to say a copy of a file that already exists, so it is not written at all.

What the columns are, and where they come from
----------------------------------------------

+----------------------------------------------+------------------------------------+--------------------------------+
| Columns                                      | From                               | Present when                   |
+==============================================+====================================+================================+
| contig or kmer, length, nb_merged_kmers,     | the assembly, or the merge of the  | always                         |
| sequence, the p-values by dimension          | method                             |                                |
+----------------------------------------------+------------------------------------+--------------------------------+
| mapped, chrom, start, end, strand, mapq,     | contigs_and_position.py,           | MAPPING_KMERS, or              |
| pass_filters                                 | outliers_and_position.py           | MAPPING_CONTIGS for the        |
|                                              |                                    | contigs                        |
+----------------------------------------------+------------------------------------+--------------------------------+
| genes, gene_notes                            | the bed of bedtools intersect, ID= | INTERSECT                      |
|                                              | and Note= of the GFF               |                                |
+----------------------------------------------+------------------------------------+--------------------------------+
| hit, identity_percent, alignment_length,     | the best hit of diamond blastx, by | DIAMOND, contigs only          |
| evalue, bitscore, hit_description            | bitscore                           |                                |
+----------------------------------------------+------------------------------------+--------------------------------+
| n_male_kmers, coverage_male, n_female_kmers, | contigs_sex_kmers.tsv              | SEX_DETECTION, LFMM contigs    |
| coverage_female, z_male, z_female, sex_tag   |                                    | only                           |
+----------------------------------------------+------------------------------------+--------------------------------+
| males_carrying, females_carrying, sex_class  | sex_kmers.tsv                      | SEX_DETECTION, LFMM kmers only |
+----------------------------------------------+------------------------------------+--------------------------------+

A module that did not run leaves **no column**, not an empty one. The same goes for the summary:
a line whose source is absent is left out rather than written as a zero, an absence of measure and
a measure of zero reading the same way in a table and meaning the opposite.

Results are in ``14.ANNOTATION``, one directory per element and per method —
``OUTLIERS_{method}`` and ``CONTIGS_{method}`` — plus ``ALLKMERS`` for the global mode:

+--------------------------------------+------------------------------------------------------+
| File                                 | Content                                              |
+======================================+======================================================+
| outliers_annotation_{method}.tsv     | one line per outlier kmer                            |
+--------------------------------------+------------------------------------------------------+
| contigs_annotation_{method}.tsv      | one line per assembled contig                        |
+--------------------------------------+------------------------------------------------------+
| \*_summary.tsv                       | the counts the report shows, one line per question   |
+--------------------------------------+------------------------------------------------------+
| intersect_stats/                     | the same bed read per gene, see :doc:`intersect`     |
+--------------------------------------+------------------------------------------------------+

Why one table and not three
---------------------------

Because the interesting questions cross the modules. *Which contigs are tagged MALE, carry a
diamond hit, and fall in no gene of the annotation?* Neither the sex detection, nor diamond, nor
the intersect can answer that alone, and on one line it is a filter. The report reads these tables
in the **Annotation** section of each element, on the page of the method, rather than giving a
section to each module.

.. warning::

    **mapped on the reference** only means "not unmapped". A contig or a kmer of a repeated region
    is placed with a mapping quality of 0, that is to say anywhere, so the summary also counts
    those **placed over the mapping filters** (``PARAMS/MAPPING_KMERS/FILTER_FLAG`` and
    ``FILTER_QUAL``, the ``pass_filters`` column). When the two differ a lot, the reference tells
    you less than its first line suggests.

    The **genes** are not concerned: ``bedtools intersect`` is given the bam unfiltered, but the
    bed is read over ``PARAMS/INTERSECT/FILTER_MAPQ_STATS``, with the same strict comparison as
    ``stats_intersect.py``, so the merged table and the per-gene statistics beside it count the
    same genes. An element falling in two overlapping genes is one line of the table and two of
    the statistics, which is why the two numbers differ slightly.

.. note::

    The number to read first, when **DIAMOND** ran, is **recognised by diamond only**: the contigs
    that fall in no gene of the annotation and that diamond still names. One inside an annotated
    gene already has a function; diamond earns its place on the others — which, in a
    reference-free analysis, are the ones worth looking at. That line and **recognised by
    diamond** need no alignment on the reference at all, which is what makes them the solid ones.

Both scripts have a CLI and run outside the workflow:

.. code-block:: bash

   outliers_annotation.py -p outliers_with_position.csv -i <bed> -m 15 \
       --sex sex_kmers.tsv -o table.tsv --summary summary.tsv

   contigs_annotation.py -c <mergetags.csv> -s <mergetags.fasta> -p contigs_with_position.tsv \
       -i <bed> -m 15 -d <diamond hits> --sex contigs_sex_kmers.tsv \
       -o table.tsv --summary summary.tsv

See :doc:`intersect` for the per-gene statistics, :doc:`diamond` for the search itself, and
:doc:`sex_detection` for the sex columns.

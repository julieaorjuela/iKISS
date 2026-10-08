INTERSECT
---------------

iKISS uses bedtools intersect to calculate how many kmers/contigs are mapped in **FEATURES** (gene by default).

These **FEATURES** are filtered from the annotation **GFF** file before use bedtools intersect.

iKISS filters the kmers/contigs on their mapping quality with **FILTER_MAPQ_STATS**, and keeps in
the statistics the features carrying at least **FILTER_NB_KMERS_BY_FEATURE** kmers (or
**FILTER_NB_CONTIGS_BY_FEATURE** contigs).

.. code-block:: yaml

   PARAMS:
      INTERSECT:
            GFF : 'reference.gff'
            FEATURE : 'gene'
            FILTER_MAPQ_STATS: '15'
            FILTER_NB_CONTIGS_BY_FEATURE: 1
            FILTER_NB_KMERS_BY_FEATURE : 10

The counts are written in ``14.ANNOTATION``, one directory per mapping (all the kmers, the
outliers of each method, the contigs of each method).


Each of those directories holds three files written by ``stats_intersect.py``, which read that bed
**one line per gene**:

+-------------------------------------+-------------------------------------------------------------+
| File                                | Content                                                     |
+=====================================+=============================================================+
| nb_feature_by_gene.csv              | one line per (sequence, gene) with the number of kmers or   |
|                                     | contigs it carries, every gene hit                          |
+-------------------------------------+-------------------------------------------------------------+
| nb_feature_by_gene_filter.csv       | the same, keeping only the genes reaching                   |
|                                     | **FILTER_NB_KMERS_BY_FEATURE** (or **_CONTIGS_**)           |
+-------------------------------------+-------------------------------------------------------------+
| nb_feature_by_chr.csv               | per sequence of the reference: the kmers or contigs of the  |
|                                     | kept genes, then the number of those genes                  |
+-------------------------------------+-------------------------------------------------------------+

Next to them, the directories of the outliers and of the contigs hold the **merged table**, which
reads the same bed the other way round, one line per kmer or per contig, with everything else the
workflow knows about it: ``outliers_annotation_{method}.tsv`` and
``contigs_annotation_{method}.tsv``, each with its summary of counts. The genes there are read over
the same **FILTER_MAPQ_STATS**, so the two readings of a bed never disagree. A kmer falling in two
overlapping genes is one line of the merged table and two of the statistics, which is why the two
numbers differ slightly.

In the report
^^^^^^^^^^^^^^

The pages of PCADAPT and LFMM summarise those counts in two sections, **Outliers and annotation**
for the kmers and **Contigs and annotation** for the contigs of the assembly. Each of them says how
many genes were hit and how many reach the filter, and draws:

* the genes carrying the most kmers (or contigs), the 20 first of them,
* how the kmers spread over the genes, which shows whether a handful of genes carry everything,
* the genes and the kmers by sequence of the reference, when the reference has more than one
  (a reference in one piece, like the one of the data test, skips that plot).

The table of the 20 genes is followed, in the same section, by the **merged table** of the element:
its counts, the best diamond hits when the module ran, and a word on the sex when it did. There is
no separate section per module -- a reader follows a method, not a module -- and the whole point of
gathering them is that a question like *which contigs are sex linked, named by diamond, and in no
gene* is answered on one line.

The page is a quarto document of ``REPORT/BOOK``: to see more genes, change
``nlargest(20, 'counts')`` in its code and render it again.

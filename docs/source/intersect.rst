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

The counts are written in ``14.STATS_INTERSECT``, one directory per mapping (all the kmers, the
outliers of each method, the contigs of each method).



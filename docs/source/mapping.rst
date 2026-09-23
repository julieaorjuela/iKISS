MAPPING_KMERS
-------------------

MAPPING_KMERS section in PARAMS can optionally be used to align kmers to a genomic reference. It could give a idea of selected regions in a genome.

.. code-block:: yaml

   PARAMS:
      MAPPING_KMERS:
         REF: "reference.fasta"
         MODE : bwa-aln
         INDEX_OPTIONS: ""
         OPTIONS : "-n 0.04"
         FILTER_FLAG : 4
         FILTER_QUAL : 10
         PLOT_CHROMOSOMES : []


Use a reference file in the **REF** section.

Parameter **MODE** using  *bwa-aln* or *bwa-mem2*

Set up the **INDEX_OPTIONS** according to the MODE you have chosen.

   If *bwa-mem2* leaf empty

   If *bwa-aln* "-a bwtsw" or ""

Set options according of chosen mapper in the **OPTIONS** key.

   If *bwa-mem2* default parameters -A 1 -B 4;

   If *bwa-aln* -n 0.04

Obtained bam could be filtered using **FILTER_FLAG** (-F 4 by default) and **FILTER_QUAL** (mapq>10 by defaut) params.

**PLOT_CHROMOSOMES** gives the sequences of the reference drawn in the manhattan plots of the
report, with the names they have in the reference:

.. code-block:: yaml

   PLOT_CHROMOSOMES : ['NC_052392.1', 'NC_052393.1']

If the list is empty, iKISS draws every sequence of the reference when it has 100 or less,
otherwise the 100 longest ones (it says so in the report). A name that is not in the reference is
reported in the manhattan page and ignored.

The manhattan page also shows the contigs assembled from the outliers when
**PARAMS/ASSEMBLY_KMERS/MANHATTAN_CONTIGS** is activated.

.. note::

    The manhattan page of the report is a template: it stays in ``REPORT/BOOK/manhattan.qmd`` next
    to the data it reads, with the paths of your run already filled in, so you can change the
    chromosomes or the plot settings and render it again with ``quarto render manhattan.qmd``.

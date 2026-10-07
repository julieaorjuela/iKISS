DIAMOND module
==============

**DIAMOND** puts a function on the contigs assembled from the outliers: they are translated in six
frames and searched against a **protein** database with
`diamond blastx <https://github.com/bbuchfink/diamond>`_. It needs **ASSEMBLY_KMERS**.

.. code-block:: yaml

   WORKFLOW:
      DIAMOND : true

   PARAMS:
      DIAMOND:
         DB : '/path/to/nr.dmnd'
         EVALUE : 0.00001
         MAX_HITS : 5

+---------------------+------------------------------------------------+----------------+
| Type                | Description                                    | Default Value  |
+=====================+================================================+================+
| DB                  | A protein database **already formatted for     |       ''       |
|                     | diamond** (a .dmnd file)                       |                |
+---------------------+------------------------------------------------+----------------+
| EVALUE              | Hits above this e-value are not written        |    0.00001     |
+---------------------+------------------------------------------------+----------------+
| MAX_HITS            | Hits kept per contig in the raw output; the    |       5        |
|                     | merged table keeps the best one                |                |
+---------------------+------------------------------------------------+----------------+

The database
------------

.. warning::

    Diamond cannot read a BLAST database, and **nt will not work**: nt is a nucleotide database,
    diamond blastx searches proteins. Point **DB** at a ``.dmnd`` built from a protein fasta
    (``nr``, Swiss-Prot, or the proteome of a related species):

    .. code-block:: bash

       diamond makedb --in uniprot_sprot.fasta.gz -d swissprot

    Swiss-Prot is small, curated, and gives clean protein names; ``nr`` is far bigger and full of
    "hypothetical protein". The diamond that reads a database must be at least as recent as the
    one that built it.

iKISS does not add diamond to its own container: the module runs in an image of its own, which
snakemake pulls on first use. To use your own, put its path in ``APPTAINER/DIAMOND`` of the
``tools_path.yaml`` of your profile; with env-modules, ``ENV-MODULES/DIAMOND`` names the module.

Which contigs are searched
--------------------------

All the contigs the assembly kept, that is the ones longer than
**PARAMS/ASSEMBLY_KMERS/FILTER_CONTIG_SIZE**. There is no second threshold, but iKISS **warns**
when that one is under 150 bases: a shorter contig translates into fewer than 50 amino acids and
its hits mean little. Raise **FILTER_CONTIG_SIZE** if the short contigs are of no use to you, or
read their hits with caution.

Results are in ``19.CONTIGS_DIAMOND/{method}``:

+------------------------------------+---------------------------------------------------------+
| File                               | Description                                             |
+====================================+=========================================================+
| contigs_diamond_{method}.tsv       | the raw hits of diamond, **MAX_HITS** per contig        |
+------------------------------------+---------------------------------------------------------+
| contigs_annotation_{method}.tsv    | **one line per contig**: its length, the outlier kmers  |
|                                    | it merges, where it maps, the genes it falls in, and    |
|                                    | its best hit with the description                       |
+------------------------------------+---------------------------------------------------------+
| contigs_annotation_{method}_       | the counts the report shows                             |
| summary.tsv                        |                                                         |
+------------------------------------+---------------------------------------------------------+

The merged table is the point of the module. It gathers what was scattered: the assembly gives the
length and the number of outlier kmers, **MAPPING_CONTIGS** the position on the reference,
**INTERSECT** the genes the contig falls in, and diamond what it looks like. The position is read
whenever **MAPPING_CONTIGS** is on, whether or not the contig Manhattan plot is drawn
(**MANHATTAN_CONTIGS**): asking for it is what makes ``contigs_position`` run.

It holds **one line per contig searched**, that is per contig of the filtered fasta, and so does
every line of the summary but the first. The assembly can write an order of magnitude more contigs
than it keeps, and counting a diamond hit against all of them would measure it on contigs that
were never submitted.

.. note::

    The number to read first is **contigs recognised by diamond only**: those that fall in no gene
    of the annotation, and that diamond still names. A contig inside an annotated gene already has
    a function; diamond earns its place on the others — which, in a reference-free analysis, are
    the ones worth looking at. That line, and **recognised by diamond**, need no alignment on the
    reference at all, which is what makes them the solid ones.

.. warning::

    **mapped on the reference** only means "not unmapped". A contig of a repeated region is placed
    with a mapping quality of 0, that is to say anywhere, so the summary also counts the contigs
    **placed over the mapping filters** (``PARAMS/MAPPING_KMERS/FILTER_FLAG`` and ``FILTER_QUAL``,
    the ``pass_filters`` column of the table). When the two differ a lot, the reference tells you
    less than its first line suggests.

    The **genes** are not concerned: ``bedtools intersect`` is given the bam unfiltered, but the
    bed is read over ``PARAMS/INTERSECT/FILTER_MAPQ_STATS``, with the same strict comparison as
    ``stats_intersect.py``, so this table and the statistics of ``14.STATS_INTERSECT`` count the
    same genes.

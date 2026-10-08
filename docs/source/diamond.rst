DIAMOND
=======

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
         OPTIONS : ''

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
| OPTIONS             | Passed to ``diamond blastx`` as it is written  |       ''       |
|                     | (see **Memory and speed** below)               |                |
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

Memory and speed
----------------

Two things decide how long the search takes, and neither belongs to the profile. The profile
reserves the **job**: its cores through ``set-threads``, its memory through ``set-resources``
(see :doc:`edit_profile`); ``-p`` is already passed from the threads of the rule. **OPTIONS**
carries diamond's own flags, which are arguments of the tool and not resources of the job, so no
profile can pass them.

``--block-size`` (``-b``) is the slice of the database diamond loads at a time, and the main lever
on real data: the default of ``2.0`` peaks at roughly 12 GB, and the cost is about **six times its
value in GB**. ``--sensitive`` and ``--very-sensitive`` trade time for remote hits, the default
being ``--fast``.

.. warning::

    Raise ``-b`` and the memory of the rule **together**. Asked for more memory than its slurm
    allocation, the job is killed; and since the memory of a node varies from one partition — and
    one node — to the next, memory must be *requested* rather than hoped for. A request no node
    can satisfy does not fail either: the job waits in the queue, which ``squeue`` shows at once.

    ``BENCHMARK/benchmark_summary.tsv`` of your own run gives the ``max_rss`` the rule really
    reached, which is the only figure worth sizing on.

.. note::

    Do not split the contigs across jobs to go faster. diamond streams the database through
    memory in blocks, so N chunks of query would read the whole database N times; the query side
    of a run on assembled contigs is tiny next to a protein database. Give one job more cores and
    a bigger block instead.

Which contigs are searched
--------------------------

All the contigs the assembly kept, that is the ones longer than
**PARAMS/ASSEMBLY_KMERS/FILTER_CONTIG_SIZE**. There is no second threshold, but iKISS **warns**
when that one is under 150 bases: a shorter contig translates into fewer than 50 amino acids and
its hits mean little. Raise **FILTER_CONTIG_SIZE** if the short contigs are of no use to you, or
read their hits with caution.

The raw hits are in ``19.CONTIGS_DIAMOND/{method}/contigs_diamond_{method}.tsv``, **MAX_HITS** per
contig.

Diamond is one source among others, so what it found is **not** read there but in the merged table
of the annotation, ``14.ANNOTATION/CONTIGS_{method}/``: one line per contig, next to the genes of
the intersect, the position on the reference and the sex of the contig. That table exists whether
or not diamond ran, and this module only adds its columns to it — the hit, its identity, its
e-value, its bitscore and the description of the subject. See :doc:`annotation` for the table, its
summary and how to read them.

The contigs it covers are the ones of the filtered fasta, so a hit is counted against the contigs
that were actually submitted: the assembly can write an order of magnitude more than it keeps.

.. note::

    In the report, what diamond found is not a section of its own: it closes **Contigs and
    Annotation** on the page of the method, next to the genes and the sex, so the three can be
    read against each other.

    The number to read first is **recognised by diamond only**: the contigs that fall in no gene
    of the annotation, and that diamond still names. One inside an annotated gene already has a
    function; diamond earns its place on the others — which, in a reference-free analysis, are the
    ones worth looking at.

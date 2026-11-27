SEX_DETECTION
=================

SEX_DETECTION looks for the kmers carried by one sex only, and for the contigs that carry them.

The sex is read from a column of the **PHENOTYPE_FILE** of LFMM. That column is kept out of the
phenotype PCA and added back next to the components, so LFMM tests it like any other phenotype:
the kmers of the sex are the ones LFMM finds significant for that column, with the
**CORRECTION** and the **ALPHA** of LFMM applied over all the kmers.

.. code-block:: yaml

   WORKFLOW:
      LFMM : true
      ASSEMBLY_KMERS : true
      SEX_DETECTION : true

   PARAMS:
      SEX_DETECTION:
         COLUMN : 'group'
         MALE : 1
         FEMALE : 2
         MIN_FREQ : 0.7
         MAX_FREQ : 0.3

+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| Parameter                 | Description                                                                                                         |
+===========================+=====================================================================================================================+
|   COLUMN                  | Name of the column of **PHENOTYPE_FILE** holding the sex of the samples.                                            |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
|   MALE                    | Value of that column for the males. LFMM tests the column as a phenotype, so it must be a number.                   |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
|   FEMALE                  | Value of that column for the females.                                                                               |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
|   MIN_FREQ                | Minimum frequency of the kmer in the sex that carries it.                                                           |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
|   MAX_FREQ                | Maximum frequency of the kmer in the other sex.                                                                     |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+

.. note::

    SEX_DETECTION needs **LFMM** (the kmers come from its pvalues) and **ASSEMBLY_KMERS** (the kmers
    are mapped on the contigs of the LFMM outliers). PCADAPT is not needed.

.. note::

    The sex can be the only phenotype of the run: in that case the phenotype file holds
    ``accession_id`` and that column, and **PARAMS/LFMM/PHENOTYPE_PCA_ANALYSIS** must be ``false``
    since there is nothing left to reduce once the sex is kept out of the PCA.

.. note::

    **The column does not have to be filled for every sample.** ``PHENOTYPE_FILE`` may cover more
    samples than the run — ``SAMPLES_FILE`` is the authority on what is analysed — and a sample of
    ``SAMPLES_FILE`` whose sex is neither *MALE* nor *FEMALE* is left out of the sex detection,
    its kmers staying in the rest of the analysis. An **empty** sex cell is a hole of the phenotype
    file like any other: the sample also leaves LFMM (see :doc:`lfmm`). iKISS prints a warning
    naming those samples before the run starts, and the sex detection counts its samples on the
    file it really reads: with **PHENOTYPE_PCA_ANALYSIS**, the samples LFMM kept.

    It does **refuse to start** when one of the two sexes ends up empty among the analysed samples,
    since the detection compares the two. That is checked before the first job, not after the kmers
    have been counted.

iKISS reads the presence/absence pattern of those kmers in the kmers table and gives each of them
a class:

* **MALE** if it is present in at least *MIN_FREQ* of the males and in at most *MAX_FREQ* of the females,
* **FEMALE** for the opposite,
* **NONE** otherwise.

The frequencies are computed with the real number of samples of each sex.

Results are written in ``17.SEX_DETECTION``:

+---------------------------------+-------------------------------------------------------------------------------------+
| File                            | Description                                                                         |
+=================================+=====================================================================================+
| sex_kmers.tsv                   | one line per kmer: ``sequence, nM1, nM0, nF1, nF0, M1, F1, class``. ``nM1`` is the  |
|                                 | number of males carrying the kmer, ``M1`` the corresponding frequency.              |
+---------------------------------+-------------------------------------------------------------------------------------+
| male_kmers.fasta                | the MALE kmers                                                                      |
| female_kmers.fasta              | the FEMALE kmers                                                                    |
+---------------------------------+-------------------------------------------------------------------------------------+
| contigs_sex_kmers.tsv           | one line per contig of ``11.ASSEMBLY_OUTLIERS_LFMM``: ``contig, length,             |
|                                 | n_male_kmers, coverage_male, n_female_kmers, coverage_female, z_male, z_female,     |
|                                 | tag``. A contig of a sex specific region stands out on one z-score and not on the   |
|                                 | other; the ``tag`` is MALE, FEMALE or NONE, with the same MIN_FREQ / MAX_FREQ as    |
|                                 | the kmers applied to the share of its kmers that are male kmers.                    |
+---------------------------------+-------------------------------------------------------------------------------------+
| \*_kmers_vs_contigs.sorted.bam  | the mapping of the kmers of each sex on the contigs, with its ``samtools coverage`` |
+---------------------------------+-------------------------------------------------------------------------------------+
| sex_contigs.bed                 | where the contigs tagged MALE or FEMALE align on the reference, the tag being the   |
|                                 | last column. Primary alignments only, and only those over                           |
|                                 | **FILTER_MAPQ_STATS**                                                               |
+---------------------------------+-------------------------------------------------------------------------------------+
| sex_contigs_intersect           | the intersection of that bed with the **FEATURE** of the annotation                 |
| _annotation.bed                 |                                                                                     |
+---------------------------------+-------------------------------------------------------------------------------------+
| sex_contigs_by_feature.tsv      | one line per **gene** hit: ``sequence, gene, gene_start, gene_stop, features,       |
|                                 | male_contigs, female_contigs, contigs``. ``features`` lists the features it was     |
|                                 | found through, which are the transcripts when **FEATURE** is ``mRNA``               |
+---------------------------------+-------------------------------------------------------------------------------------+
| sex_intersect_stats.tsv         | per sex: the tagged contigs, how many of them fall in a feature, with the           |
|                                 | percentage, the genes they hit and the features those genes were found through      |
+---------------------------------+-------------------------------------------------------------------------------------+

.. note::

    Those two per-element tables are also **joined into the merged tables of the annotation**, in
    ``14.ANNOTATION/CONTIGS_LFMM/`` and ``14.ANNOTATION/OUTLIERS_LFMM/``: the contigs gain
    ``n_male_kmers``, ``coverage_male``, ``n_female_kmers``, ``coverage_female``, ``z_male``,
    ``z_female`` and ``sex_tag``, the kmers gain ``males_carrying``, ``females_carrying`` and
    ``sex_class``. For **LFMM only**, the sex detection hanging off it.

    This is what lets a question be asked in one line that neither table answers alone: which
    contigs are tagged MALE, carry a diamond hit, and fall in no gene of the annotation. The
    per-gene table ``sex_contigs_by_feature.tsv`` does not join, being indexed by gene and not by
    contig, and stays on its own.

Annotation of the tagged contigs
---------------------------------

The rule ``sex_intersect`` takes the contigs tagged MALE or FEMALE, reads where they align on the
reference in the bam of ``11.ASSEMBLY_OUTLIERS_LFMM`` (primary alignments only, and only those
whose mapping quality passes **PARAMS/INTERSECT/FILTER_MAPQ_STATS**, as everywhere else in the
statistics of the intersection), and intersects them with the **PARAMS/INTERSECT/FEATURE** of the
GFF using bedtools. It answers how many genes carry the sex linked contigs, and how many of those
contigs are in a gene at all.

The counts are per gene. An annotation whose **FEATURE** is ``mRNA`` gives one line per transcript
of the same gene, so the lines are grouped on the ``Parent`` attribute of the feature: a gene with
six transcripts is one gene carrying its contigs, not six. A **FEATURE** that is already the gene
has no ``Parent`` and is its own gene.

.. note::

    This step needs **INTERSECT** (for the features extracted from the GFF) and
    **PARAMS/ASSEMBLY_KMERS/MAPPING_CONTIGS** (for the alignment of the contigs on the reference).
    Without them the rest of SEX_DETECTION runs as before, and the report has no annotation
    section for the sex.

.. warning::

    LFMM corrects the association for the population structure. If the sex column *is* the main
    structure of your samples (as in the iKISS datatest, where ``group`` separates the two
    populations), LFMM finds no kmer for it and iKISS writes empty files instead of failing.

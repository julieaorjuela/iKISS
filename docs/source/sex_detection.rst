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
|                                 | n_male_kmers, n_female_kmers, z_male, z_female``. A contig of a sex specific region |
|                                 | stands out on one z-score and not on the other.                                     |
+---------------------------------+-------------------------------------------------------------------------------------+
| \*_kmers_vs_contigs.sorted.bam  | the mapping of the kmers of each sex on the contigs, with its ``samtools coverage`` |
+---------------------------------+-------------------------------------------------------------------------------------+

.. warning::

    LFMM corrects the association for the population structure. If the sex column *is* the main
    structure of your samples (as in the iKISS datatest, where ``group`` separates the two
    populations), LFMM finds no kmer for it and iKISS writes empty files instead of failing.

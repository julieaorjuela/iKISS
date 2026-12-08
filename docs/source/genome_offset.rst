GENOME_OFFSET
=================

iKISS includes GENOME_OFFSET, which measures, for every sample, how far it is from the
genotype/climate association it has today once the climate has changed. It is computed with ``genetic.offset`` of
`LEA <https://bioconductor.org/packages/LEA/>`_ on the kmers LFMM associated with the phenotype.

.. code-block:: yaml

   WORKFLOW:
      LFMM : true
      GENOME_OFFSET : true

   PARAMS:
      GENOME_OFFSET:
         CLIMATE_FILE : 'DATATEST/climate/climat.txt'
         K : 4
         PCA_VARIANCE : 95
         EXCLUDE_VARS : ['onset', 'cessation']

+---------------------------+---------------------------------------------------------------------------------------------------------------------+
| Parameter                 | Description                                                                                                         |
+===========================+=====================================================================================================================+
|   CLIMATE_FILE            | Manifest of the climate scenarios (see below).                                                                      |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
|   K                       | Number of latent factors of ``genetic.offset``. It is deliberately independent of **PARAMS/LFMM/K** (see below).    |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
|   PCA_VARIANCE            | Percentage of cumulated variance kept from the PCA of the reference climate; it gives the number of components.     |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+
|   EXCLUDE_VARS            | Climatic variables to ignore. The identifiers and the coordinates are always ignored.                               |
+---------------------------+---------------------------------------------------------------------------------------------------------------------+

.. note::

    GENOME_OFFSET needs **LFMM** and is independent of SEX_DETECTION.

The climate manifest
--------------------

**CLIMATE_FILE** is a tabulated file with one line per climate scenario and the columns ``model``,
``reference``, ``past`` and ``future``. Paths that are not absolute are read next to the manifest,
so a directory of climate data can be moved as a whole.

.. code-block:: bash

   model	reference	past	future
   CanESM5_ssp585	climatemetrics_EWEMBI_1979-1989.csv	climate_CanESM5_historical_1979_1989.csv	climate_CanESM5_ssp585_2045_2055.csv
   MPI-ESM1-2-HR_ssp585	climatemetrics_EWEMBI_1979-1989.csv	climate_MPI-ESM1-2-HR_historical_1979_1989.csv	climate_MPI-ESM1-2-HR_ssp585_2045_2055.csv

The ``past`` cell may be left empty: that scenario then has no past climate, and the two plots
that use it (``pca_reference_vs_past.png``, ``pca_past_vs_future.png``) are not written. This is
the case of the WorldClim CMIP6 projections, which have no past simulation per model:
``extract_clima_offset.qmd`` writes such a manifest from the coordinates of the samples (see
:doc:`extract_clima`).

.. code-block:: bash

   model	reference	past	future
   MPI-ESM1-2-HR_ssp245	reference_worldclim.csv		future_MPI-ESM1-2-HR_ssp245_2041-2060.csv

Each of the files is a csv with one line per accession, a column ``accession``, the
coordinates (``lat`` and ``lon``, or ``latitude`` and ``longitude``) and the climatic variables.
An unnamed index column and a text column such as ``models`` are ignored. The variables used are
the numeric columns common to the files, minus the coordinates and **EXCLUDE_VARS**.

.. note::

    A sample of the run that is absent from the reference climate of a scenario is only reported
    as a warning: it is left out of the offset of that scenario, and ``samples_summary.yaml``
    counts it.

How it is computed
------------------

* the genotypes are the LFMM outliers, read from the ``.bed`` files of ``3.TABLE2BED`` by kmer sequence,
* the climatic space is the PCA of the **reference** climate (observed), keeping **PCA_VARIANCE** % of the variance,
* the **future** climate, and the **past** one when the scenario has it, are projected into that space,
* the offset is computed between the **reference** and the **future** climate; the **past** one is only used to compare the projections.

.. note::

    **What GENOME_OFFSET inherits from LFMM, and what it does not.** The *loci* are inherited: the
    offset is computed on ``7.MERGED_LFMM/merged_LFMM_outliers.csv``, so only the kmers LFMM found
    associated with the phenotype enter the model, which is why GENOME_OFFSET cannot run without
    LFMM. The *latent factors* are not inherited: ``genetic.offset`` fits its own model with
    **PARAMS/GENOME_OFFSET/K**. That separation is deliberate and is **not an inconsistency to
    fix**. The two numbers do not measure the same thing: **PARAMS/LFMM/K** is the number of
    confounders to correct for over a whole segment of tens of thousands of kmers, while
    **PARAMS/GENOME_OFFSET/K** is the dimension of the gene/climate model fitted on the few
    outliers that are left. The right value follows the set of loci, and the two sets are not the
    same one.

Results are written in ``18.GENOME_OFFSET``, one directory per model:

+---------------------------------+-------------------------------------------------------------------------------------+
| File                            | Description                                                                         |
+=================================+=====================================================================================+
| genome_offset.tsv               | ``accession, offset`` for that scenario                                             |
+---------------------------------+-------------------------------------------------------------------------------------+
| accessions_kept.tsv             | the samples used, and the ones left out for a missing genotype or a missing climate |
| accessions_removed.tsv          |                                                                                     |
+---------------------------------+-------------------------------------------------------------------------------------+
| climate_variables.tsv           | the variables kept for the PCA                                                      |
+---------------------------------+-------------------------------------------------------------------------------------+
| pca_variance.png                | cumulated variance of the climate PCA                                               |
+---------------------------------+-------------------------------------------------------------------------------------+
| pca_reference_vs_past.png       | the climates projected in the PCA space, two by two (the two plots with the past    |
| pca_reference_vs_future.png     | are only written when the scenario has a past climate)                              |
| pca_past_vs_future.png          |                                                                                     |
+---------------------------------+-------------------------------------------------------------------------------------+
| offset.png                      | the offset of every sample                                                          |
+---------------------------------+-------------------------------------------------------------------------------------+
| offset_map.png                  | the offset on a map, drawn on the bounding box of the coordinates of the samples    |
+---------------------------------+-------------------------------------------------------------------------------------+

``genome_offset_all_models.tsv`` puts the scenarios side by side (one column per model, plus the
mean and the standard deviation): a sample with a high offset whatever the model is a robust
result, one that stands out for a single model is not.

.. note::

    That page of the report **shows** the figures the rule wrote. iKISS also writes
    ``REPORT/MANIPULATION/genomeoffset_manipulation.qmd``, with the paths of your run already filled in,
    which **draws** them: the scenarios compared, one scenario ranked, the map, the PCA of the
    climate and the loadings that say which variable makes its axes — so the colours, the samples
    kept and the scenario shown are yours to change. Its last cell calls ``genome_offset.R``
    again, which is the only way to compute the offset with another **K** or other variables
    without editing the configuration.

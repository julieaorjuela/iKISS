Pipeline configuration file
====================================

Before to run iKISS, create and adapt the pipeline on the `configfile.yaml`.

.. code-block:: bash

   ikiss create_config -c configfile.yaml

Three sections are described on the `configfile.yaml` file.

Data section
-------------------

First, adapt the `configfile.yaml` file with the fastq path (FASTQ) and the outfile path (OUTPUT) in the `DATA` section.

.. code-block:: yaml

   DATA:
      FASTQ: './DATATEST/fastq'
      OUTPUT: './OUTPUT-KISS/'

.. warning::

    if you are using illumina paired reads, you need rename reads SAMPLE_R1.fastq.gz and SAMPLE_R2.fastq.gz. For single reads use SAMPLE_R1.fastq.gz

.. note::

    iKISS uses compressed and decompressed fastq files


Workflow section
-----------------------

Chose the iKISS steps using the section WORKFLOW and parameter it with the PARAMS sections.

In WORKFLOW section, several modes can be launched:

+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| Tool                 | Description                                                                                                                 |
+======================+=============================================================================================================================+
| **KMERS_MODULE**     | Convert reads in kmers, filter them and create a format ready to use in population genomics                                 |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| **PCA**              | A plain PCA of the samples on one segment of kmers, and the kmers that build its dimensions.                                |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| **PCADAPT**          | Detects genetic markers (kmers) involved in biological adaptation and provides outlier detection based on Principal         |
|                      | Component Analysis (PCA).                                                                                                   |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| **LFMM**             | Used by iKISS for testing correlations between kmers and environmental data.                                                |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| **SNMF**             | Optionally used to compute least-squares estimates of ancestry proportions and ancestral allelic frequencies.               |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| **MAPPING_KMERS**    | Optionally used to align kmers to a genomic reference (if a reference is available).                                        |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| **ASSEMBLY_KMERS**   | Optionally assembles significant kmers obtained by pcadapt or lfmm.                                                         |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| **DIAMOND**          | Optionally annotates the assembled contigs with diamond blastx, against a protein database.                                 |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| **INTERSECT**        | Optionally calculates how many kmers (if MAPPING_KMERS is activated) or contigs (if ASSEMBLY_KMERS is activated) are found  |
|                      | in FEATURES (gene by default).                                                                                              |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| **SEX_DETECTION**    | Optionally selects the kmers carried by one sex only, from a sex column of the phenotype file, and the contigs that carry   |
|                      | them. Needs LFMM and ASSEMBLY_KMERS.                                                                                        |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+
| **GENOME_OFFSET**    | Optionally computes the genomic offset of every sample between a reference and a future climate. Needs LFMM.                |
+----------------------+-----------------------------------------------------------------------------------------------------------------------------+

.. note::

    `KMERS_MODULE` step has to be activated by default.

.. note::

    `PCADAPT`, `LFMM`, `SNMF`, `MAPPING` or `ASSEMBLY` are optional. Active or deactivate these steps using true or false.


.. code-block:: yaml

    WORKFLOW:
        # convert reads in kmers and computes a binary matrix
        KMERS_MODULE : true
        # structure genotype based in ancestry
        SNMF: true
        # structure genotype based in pca
        PCADAPT : true
        # calculate association between genotype and phenotype
        LFMM : true
        # mapping of kmers over a genomic reference
        MAPPING_KMERS: true
        # assembly kmers outliers detected by pcadapt and lfmm
        ASSEMBLY_KMERS : true
        # intersect outliers position (directly kmers or contigs) and features in a gff
        INTERSECT : true
        # sex linked kmers, from a sex column of the phenotype file (needs LFMM and ASSEMBLY_KMERS)
        SEX_DETECTION : true
        # genomic offset of the samples between a reference and a future climate (needs LFMM)
        GENOME_OFFSET : true


.. note::

    There is **no flag for the annotation**. The merged tables of :doc:`annotation`, one line per
    outlier kmer and one per assembled contig, are written as soon as a method is on and at least
    one of **INTERSECT**, **DIAMOND** or **SEX_DETECTION** has something to add. A flag you would
    have to set to true for the three others to be of any use would only be a trap.


Params section
--------------------

In the PARAMS section, parameters of tools can be modified and adapted.

Please check the documentation of module you are interested to parameter integrated tools.


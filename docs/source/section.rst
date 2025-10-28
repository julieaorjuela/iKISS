DATA section
--------------------

.. code-block:: yaml

   DATA:
      FASTQ: './DATATEST/fastq'
      OUTPUT: './OUTPUT-KISS/'

.. warning::

    if you are using illumina paired reads, you need rename reads SAMPLE_R1.fastq.gz and SAMPLE_R2.fastq.gz. For single reads use SAMPLE_R1.fastq.gz

.. note::

    iKISS uses compressed and decompressed fastq files


WORKFLOW section
-----------------------

Parameter iKISS steps using the section WORKFLOW and parameter it with the PARAMS sections.

In WORKFLOW section:

   KMERS_GWAS step has to be activated by default.

   PCADAPT, LFMM, SNMF, MAPPING or ASSEMBLY are optional. Active or deactivate these steps using true or false.


**KMERS_GWAS** convert reads in kmers, filter them and create a format ready to use in population genomics!

**PCADAPT** detects genetic markers (kmers here ^^) involved in biological adaptation and provides outlier detection based on Principal Component Analysis (PCA).

**LFMM** is used by iKISS for testing correlations between kmers and environmental data.

**SNMF** can optionally be used to  compute least-squares estimates of ancestry proportions and ancestral allelic frequencies.

**MAPPING_KMERS** can optionally be used to align kmers to a genomic reference (if a reference is available ! ).

**ASSEMBLY_KMERS** can optionally assembly significant kmers obtained by pcadapt or lfmm.

**INTERSECT** can optionally calculate how many kmers (if MAPPING_KMERS is activated ) or contigs (if ASSEMBLY_KMERS is activated) are found in FEATURES (gene by default)

.. code-block:: yaml

   WORKFLOW:
      KMERS_MODULE : true
      PCADAPT : true
      LFMM : true
      SNMF : true
      MAPPING_KMERS: true
      ASSEMBLY_KMERS: true
      INTERSECT: True

PARAMS section
--------------------

In the PARAMS section, tools parameters can be modified and adapted.


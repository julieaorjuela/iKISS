.. image:: ./kiss/logo_kiss.png
   :width: 400
   :alt: kiss Logo
   :align: center


|PythonVersions| |SnakemakeVersions| |Singularity|

.. contents:: Table of Contents
    :depth: 2


**Homepage:** https://forge.ird.fr/diade/orjuela_kiss

About KIsS 
===============

**KIsS (Kmer Inference sSelection)** is a snakemake pipeline able to decompose reads into kmers and extract kmers under selection. 

KIsS uses KmersGWAS https://github.com/voichek/kmersGWAS, pcadapt https://cran.r-project.org/web/packages/pcadapt/readme/README.html and lfmm https://bcm-uga.github.io/lfmm/articles/lfmm to select genomics regions under selection.

1. Install dependances and clone KIsS 
=============================================

Check dependances for KIsS : python and singularity

Install  singularity and python3 in your local machine OR use module load to add singularity and python3 in your environment if you are working in a cluster :

.. code-block:: bash

   module load system/python/3.8.12
   module load system/singularity/3.6.0


In futur, KIsS will be available as a PyPI package, for now you have to install KIsS as a developer (-e option) 

.. code-block:: bash

   git clone https://forge.ird.fr/diade/KIsS.git 
   cd KIsS
   python3 -m pip install -e .


1.1 Installing KIsS in cluster mode
-----------------------------------

Install KIsS in cluster mode using **singularity** container from kiss_utilities https://itrop.ird.fr/kiss_utilities/

.. code-block:: bash

   kiss install_cluster --help
   kiss install_cluster --scheduler slurm --env singularity
   

1.2 Installing KIsS in local mode 
-----------------------------------

.. code-block:: bash

   kiss install_local --help
   kiss install_local


2. Running a datatest
=============================================

Running test with a datatest from KIsS_utilities in a repertory TEST

.. code-block:: bash

   kiss test_install --help
   kiss test_install -d TEST


2.1 In CLUSTER mode
-------------------

Launching suggested command line done by KIsS, in CLUSTER mode : 

.. code-block:: bash

   kiss run_cluster --help
   kiss run_cluster --config TEST/data_test_config.yaml

If singularity was selected in installation of KIsS, it could be needed to give argument --singularity-args \"--bind $HOME\" to Snakemake, by using :

.. code-block:: bash

   kiss run_cluster --help
   kiss run_cluster -c TEST/data_test_config.yaml --singularity-args \"--bind $HOME\"
   # @IFB
   kiss run_cluster -c TEST/data_test_config.yaml --singularity-args \" --bind /shared:/shared \"



**Important Note** : In i-Trop cluster, run KIsS using ONLY a node, data has to be in "/scratch" of chosen node. Use `nodelist : nodeX` parametter inside of cluster_config.yaml file.


2.2 In LOCAL mode
-----------------

launching suggested command line done by KIsS, in LOCAL mode: 

.. code-block:: bash

   kiss run_local --help
   kiss run_local -t 8 -c TEST/data_test_config.yaml --singularity-args \"--bind $HOME\"

In local mode, its possible to allocate threads to some rules using `--set-threads` snakemake argument such as

.. code-block:: bash

    kiss run_local -t 8 -c TEST/data_test_config.yaml --set-threads kmers_gwas_per_sample=4 mapping_kmers=2 filter_bam=2 kmer_position_from_bam=4 pcadapt=2 extract_kmers_from_bed=2


3. Running your data
========================


3.1. Adapt config.yaml
------------------------

Before to run KIsS, adapt `config.yaml` by using : 

.. code-block:: bash

   kiss create_config


Adapt `config.yaml` file with path to fastq files (FASTQ) and outfile (OUTPUT) in the `DATA` section. 

.. code-block:: yaml

   DATA:
      FASTQ: './DATATEST/fastq'
      OUTPUT: './OUTPUT-KISS/'


3.1.1 WORKFLOW section
--------------------

Parameter KIsS steps using the section `WORKFLOW` and parametter it with the `PARAMS` sections. 

In WORKFLOW section:

   * `KMERS_GWAS` step has to be activated by default. 

   * `PCADAPT`, `LFMM` and `MAPPING` are optional. Active or deactive these steps using true or false.


**KMERS_GWAS** convert reads in kmers, filter them and create a format ready to use in population genomics!

**PCADAPT** detects genetic markers (kmers here ^^) involved in biological adaptation and provides outlier detection based on Principal Component Analysis (PCA).

**LFMM** is used by KIsS for testing correlations between kmers and environmental data.

**MAPPING** can optionally be used to align kmers to a genomic reference (if it is available ! ).  

.. code-block:: yaml

   WORKFLOW:
      KMERS_MODULE : true
      PCADAPT : true
      LFMM : true
      MAPPING: true


3.1.2 PARAMS section
--------------------

In the PARAMS section, tools parameters can be modified and adapted.


=>1 KMERS_MODULE
-------------------

KMERS_GWAS module decompose reads into kmers and create a binary table of presence/absence of kmers. This table can be filter to use only most informative kmers into the populations. PLINK format outfiles are obtained in this module.

.. code-block:: yaml

   PARAMS:
      KMERS_MODULE:
         KMER_SIZE : 31
         MAC : 2
         P : 0.2
         MAF : 0.05
         B : 1000000 # nb kmers in each bed file
         SPLIT_LIST_SIZE : 100000
         MIN_LIST_SIZE : 50000


**KMER_SIZE** is the lenght of kmers (should be between 15-31)

**MAC** is the minor allele count (min allowed appearance of a kmer) 

**P** is the minimum percent of appearance in each strand form

**MAF** is the minimum allele frequency

**B** is the number of kmers in each bed file

**SPLIT_LIST_SIZE** is the nb of kmers by bed file

**MIN_LIST_SIZE** indicates the minimal number of kmers allowed in the smaller bed file after splitting


=>2 PCADAPT
--------------

PCADAPT detects kmers involved in biological adaptation and provides outlier detection based on Principal Component Analysis (PCA)

.. code-block:: yaml

   PARAMS:        
      PCADAPT:
         K : 2
         SAMPLES: "samples.txt"
         CORRECTION: 'FDR'
         ALPHA : 0.05


For PCADAPT, you need to generate a *samples.txt* file and give it to the **SAMPLES** key.

This file contains two columns (tab delimitations) : accession_id and phenotype_value. 

   **accession_id** : contains exactly same name of samples in FASTQ. 

   **phenotype_value** (int): contains sample group (wild=1, cultivated=2 for example)

.. code-block:: bash

   accession_id	phenotype_value
   Clone12	2
   Clone14	2
   Clone16	2
   Clone20	2
   Clone2	1
   Clone4	1
   Clone8	1



=>3 LFMM
----------

LFMM is used by KIsS for testing correlations between kmers and environmental data.

.. code-block:: yaml

   PARAMS:
      LFMM:
         K : 2
         PHENOTYPE_FILE: "pheno.txt"
         PHENOTYPE_PCA_ANALYSIS : false
         CORRECTION: 'BH'
         ALPHA : 0.05


**K** are the latent factors used in LFMM association analyses 

An **PHENOTYPE_FILE** is obligatory in LFMM analysis.

A PCA can reveal some 'structure' in the genotypic data and it could help you to fix K parametter. 

   If **PHENOTYPE_PCA_ANALYSIS** is true, KIsS automatically run PCA using the file given by user in the PHENOTYPE_FILE key. This PHENOTYPE_FILE can be a PCA result for example.

   If **PHENOTYPE_PCA_ANALYSIS** is false, KIsS use directly the PHENOTYPE_FILE as 'phenotype' to LFMM analysis. Kmers are used as 'genotype' data. 

Kmers outliers are obtained using a **CORRECTION** of BONFERONNI, BH or FDR model.

Modify the **ALPHA** cutoff for outlier detection


=>4 MAPPING
-------------

MAPPING section in PARAMS can optionally be used to align kmers to a genomic reference. It could give a idea of selected regions in a genome. 

.. code-block:: yaml

   PARAMS:
      MAPPING:
         REF: 'reference.fasta'
         MODE : bwa-aln
         INDEX_OPTIONS: ""
         OPTIONS : "-n 0.04"


Use a reference file in the **REF** section. 

Parametter **MODE** using  *bwa-aln* or *bwa-mem2* 

Set up the **INDEX_OPTIONS** according to the MODE you have chosen.

   If *bwa-mem2* leaf empty
   
   If *bwa-aln* "-a bwtsw" or "" 

Set options according of chosen mapper in the **OPTIONS** key. 

   If *bwa-mem2* default parameters -A 1 -B 4;
   
   If *bwa-aln* -n 0.04



3.2. Adapt cluster_config.yaml
-------------------------------


If you will run kiss in cluster, adapt `cluster_config.yaml` :  

.. code-block:: bash

   kiss create_cluster_config

Inside `cluster_config.yaml`, adapt partition to your favorite cluster and change memory and cpu number in by `__default__` key or in rules you need :

.. code-block:: bash

   __default__:
      cpus-per-task : 4
      mem-per-cpu : 10G
      partition : "normal"
      nodelist: node19
      output : 'slurm_logs/stdout/{rule}/{wildcards}.o'
      error : 'slurm_logs/error/{rule}/{wildcards}.e'
      job-name : '{rule}.{wildcards}'
      
   kmers_gwas_per_sample:
      cpus-per-task : 4
      mem-per-cpu : 10G


RULES  
-----

Here you can quickly find KIsS snakemake rules list : 

.. code-block:: bash

   rule kmers_gwas_per_sample *
   rule kmers_to_use 
   rule kmers_table
   rule extract_kmers_from_bed
   rule index_ref
   rule mapping_kmers *
   rule filter_bam *
   rule kmer_position_from_bam *
   rule merge_kmer_position 
   rule pcadapt *
   rule merge_pcadapt

* rules with a `*` can be parallelised.


4. Running KIsS
-------------------

Run KIsS by `kiss run_local` or `kiss run_cluster` as explained in "Running a datatest" section.



5. KIsS output
-------------------

This is a overwiew of KIsS output directory:

.. code-block:: bash

   
   OUTPUT-KISS/
   ├── 1.KMERS_GWAS
   │   ├── Clone12
   │   │   ├── Clone12_files.txt
   │   │   ├── Clone12_kmc3_all.kmc_pre
   │   │   ├── Clone12_kmc3_all.kmc_suf
   │   │   ├── Clone12_kmc3_canon.kmc_pre
   │   │   ├── Clone12_kmc3_canon.kmc_suf
   │   │   ├── Clone12_kmers_with_strand
   │   │   └── log
   │   │       ├── Clone12_KMERS_GWAS.e
   │   │       └── Clone12_KMERS_GWAS.o
   │   ├── Clone14
   │   └── Clone8
   ├── 2.KMERS_TABLE
   │   ├── kmers_list_paths.txt
   │   ├── kmers_table.names
   │   ├── kmers_table.table
   │   ├── kmers_to_use
   │   ├── kmers_to_use.no_pass_kmers
   │   ├── kmers_to_use.shareness
   │   ├── kmers_to_use.stats.both
   │   ├── kmers_to_use.stats.only_canonical
   │   ├── kmers_to_use.stats.only_non_canonical
   │   ├── log
   │   │   ├── KMERS_TABLE.e
   │   │   ├── KMERS_TABLE.o
   │   │   ├── KMERS_TO_USE.e
   │   │   └── KMERS_TO_USE.o
   │   └── phenotype.pheno
   ├── 3.TABLE2BED
   │   ├── log
   │   │   ├── TABLE2BED.e
   │   │   └── TABLE2BED.o
   │   ├── output_file.0.bed
   │   ├── output_file.0.bim
   │   └── output_file.0.fam
   ├── 4.EXTRACT_FASTQ
   │   ├── log
   │   │   ├── output_file.0_EXTRACT_FASTQ.e
   │   │   └── output_file.0_EXTRACT_FASTQ.o
   │   └── output_file.0.fastq
   ├── 5.RANGES
   │   ├── log
   │   │   ├── output_file.0_RANGES.e
   │   │   └── output_file.0_RANGES.o
   │   └── output_file.0
   │       ├── 1.txt
   │       ├── 2.txt
   │       ├── 3.txt
   │       └── 4.txt
   ├── 6.PCADAPT
   │   ├── log
   │   │   ├── output_file.0_1_PCADAPT.e
   ...
   │   ├── output_file.0_1_outlier.BH0.05.pcadapt.csv
   │   ├── output_file.0_1_outlier.BH0.05.pcadapt.pvalues
   │   ├── output_file.0_1_outlier.BH0.05.pcadapt.rplot
   │   ├── output_file.0_2_outlier.BH0.05.pcadapt.csv
   │   ├── output_file.0_2_outlier.BH0.05.pcadapt.pvalues
   │   ├── output_file.0_2_outlier.BH0.05.pcadapt.rplot
   │   ├── output_file.0_3_outlier.BH0.05.pcadapt.csv
   │   ├── output_file.0_3_outlier.BH0.05.pcadapt.pvalues
   │   ├── output_file.0_3_outlier.BH0.05.pcadapt.rplot
   │   ├── output_file.0_4_outlier.BH0.05.pcadapt.csv
   │   ├── output_file.0_4_outlier.BH0.05.pcadapt.pvalues
   │   └── output_file.0_4_outlier.BH0.05.pcadapt.rplot
   ├── 7.MERGED_PCADAPT
   │   ├── log
   │   │   ├── MERGED_PCADAPT.e
   │   │   └── MERGED_PCADAPT.o
   │   └── merged_pcadapt.csv
   ├── 8.MAPPING
   │   ├── log
   │   │   ├── output_file.0_vs_reference_F4MQ10.e
   │   │   ├── output_file.0_vs_reference_F4MQ10.o
   │   │   ├── output_file.0_vs_reference_MAPPING.e
   │   │   ├── output_file.0_vs_reference_MAPPING.o
   │   │   ├── reference_INDEXING.e
   │   │   └── reference_INDEXING.o
   │   ├── output_file.0_vs_reference.bam
   │   ├── output_file.0_vs_reference_F4.bam
   │   ├── output_file.0_vs_reference_F4MQ10.bam
   │   ├── output_file.0_vs_reference_sorted.bam
   │   ├── output_file.0_vs_reference_sorted.bam.bai
   │   ├── output_file.0_vs_reference_sorted.bam.idxstats
   │   ├── output_file.0_vs_reference_sorted.bam.stats
   │   └── REF
   │       ├── reference.fasta
   │       ├── reference.fasta.0123
   │       ├── reference.fasta.amb
   │       ├── reference.fasta.ann
   │       ├── reference.fasta.bwt.2bit.64
   │       ├── reference.fasta.bwt.8bit.32
   │       └── reference.fasta.pac
   ├── 9.KMERPOSITION
   │   ├── kmer_position_merged.txt
   │   ├── log
   │   │   ├── KMERPOSITION_MERGING.e
   │   │   ├── KMERPOSITION_MERGING.o
   │   │   ├── output_file.0_vs_reference_KMERPOSITION.e
   │   │   └── output_file.0_vs_reference_KMERPOSITION.o
   │   ├── output_file.0_vs_reference_KMERPOSITION.txt
   │   └── output_file.0_vs_reference_TMPKMERPOSITION.txt
   ├── BENCHMARK
   └── config_corrected.yaml


Note : we recomended to remove 1.KMER_GWAS repertory after analysis.


Authors
_______

* Julie Orjuela (IRD)
* Yves Vigouroux (IRD)

License
=======

Licencied under `CeCill-C <http://www.cecill.info/licences/Licence_CeCILL-C_V1-en.html>`_ and GPLv3.

Intellectual property belongs to IRD and authors.

API and a lot of code was recycled from culebrONT project of SouthGreen platform https://culebront-pipeline.readthedocs.io/en/latest/.

.. |PythonVersions| image:: https://img.shields.io/badge/python-3.7%2B-blue
   :target: https://www.python.org/downloads
.. |SnakemakeVersions| image:: https://img.shields.io/badge/snakemake-≥5.10.0-brightgreen.svg?style=flat
   :target: https://snakemake.readthedocs.io
.. |Singularity| image:: https://img.shields.io/badge/singularity-≥3.3.0-7E4C74.svg
   :target: https://sylabs.io/docs/
.. |readthedocs| image:: https://pbs.twimg.com/media/E5oBxcRXoAEBSp1.png
   :target: https://culebront-pipeline.readthedocs.io/en/latest/
   :width: 400px

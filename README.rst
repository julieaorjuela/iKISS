.. image:: ./kiss/logo_kiss.png
   :alt: kiss Logo
   :align: center


|PythonVersions| |SnakemakeVersions| |Singularity|

.. contents:: Table of Contents
    :depth: 2

About kiss
===============

|readthedocs|

**Homepage:** `https://forge.ird.fr/diade/orjuela_kiss`_

KIsS is a snakemake workflow able to decompose reads into kmers and extract kmers under selection. 

KisS uses KmersGWAS https://github.com/voichek/kmersGWAS and pcadapt https://cran.r-project.org/web/packages/pcadapt/readme/README.html to select genomics regions under selection.


Installing KIsS
----------------------------
 
KIsS installation as developer (-e option) 

``git clone https://forge.ird.fr/diade/orjuela_kiss.git``
``python3 -m pip install -e .``

Install KIsS in cluster mode using **singularity** container from kiss_utilities https://itrop.ird.fr/kiss_utilities/

``kiss install_cluster --scheduler slurm --env singularity``

OR Install KIsS in cluster mode using **module load**  environment on SLURM cluster

``kiss install_cluster --scheduler slurm --env modules``


Running a datatest
----------------------------

running test with a datatest from kiss_utilities in a repertory TEST

``kiss test_install -d TEST``

launching suggested command line done by kiss

``kiss run_cluster --config /shared/ifbstor1/projects/plantropomics/orjuela_kiss/TEST/data_test_config.yaml``

#if singularity was selected in installation of kiss, it could be needed to give tha argument --singularity-args \"--bind $HOME\" to Snakemake, by using :

``kiss run_cluster -c config.yaml --singularity-args \"--bind $HOME\"``


Running your data
----------------------------

Adapt config.yaml file using your data and parameter KIsS

.. code-block:: bash
   DATA:
      FASTQ: './DATATEST/fastq'
      REF: './DATATEST/ref/reference.fasta'
      OUTPUT: './OUTPUT-KISS/'

   WORKFLOW:
      KMERS_GWAS : true
      MAPPING: true

   PARAMS:
      KMERS_GWAS:
         kmer_size : 31
         mac : 2
         p : 0.2
         maf : 0.05
         b : 1000000 # nb kmers in each bed file 10000000
         SPLIT_LIST_SIZE : 100000
         MIN_LIST_SIZE : 50000
      MAPPING:
         # bwa default parameters
         options : "-A 1 -B 4 "


Authors
_______

* Julie Orjuela (IRD)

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

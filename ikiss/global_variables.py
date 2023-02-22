from pathlib import Path
DOCS = "https://forge.ird.fr/diade/iKISS/-/blob/master/README.rst"
GIT_URL = "https://forge.ird.fr/diade/iKISS"

ALLOW_FASTQ_EXT = (".fastq", ".fq", ".fq.gz", ".fastq.gz")
ALLOW_MAPPING_MODE = ("bwa-aln", "bwa-mem2")

SINGULARITY_URL_FILES = [('https://itrop.ird.fr/kiss_utilities/Singularity.kiss_tools.sif',
              'INSTALL_PATH/containers/Singularity.kiss_tools.sif')]

DATATEST_URL_FILES = ("https://itrop.ird.fr/kiss_utilities/DATATEST.zip", "DATATEST.zip")

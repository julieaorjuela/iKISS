from pathlib import Path

DOCS = "https://forge.ird.fr/diade/iKISS/-/blob/master/README.rst"
GIT_URL = "https://forge.ird.fr/diade/iKISS"

ALLOW_FASTQ_EXT = (".fastq", ".fq", ".fq.gz", ".fastq.gz")
ALLOW_FASTA_EXT = (".fasta", ".fa", ".fa.gz", ".fasta.gz")
ALLOW_MAPPING_MODE = ("bwa-aln", "bwa-mem2")
ALLOW_GFF_EXT = (".gtf", ".gff")
AVAIL_METHOD = ("LFMM", "PCADAPT")
AVAIL_DIVERSITY_METHOD = ("SNMF")

INSTALL_PATH = Path(__file__).resolve().parent
APPTAINER_URL_FILES = [('https://itrop.ird.fr/ikiss_utilities/apptainer.ikiss_tools.sif',
              'INSTALL_PATH/containers/apptainer.ikiss_tools.sif')]

DATATEST_URL_FILES = ("https://itrop.ird.fr/ikiss_utilities/DATATEST.zip", "DATATEST.zip")

# a reference with more sequences than this is not fully drawn in the report manhattan plots:
# only the MAX_CONTIGS_REPORT longest sequences are shown (see PARAMS/MAPPING_KMERS/PLOT_CHROMOSOMES)
MAX_CONTIGS_REPORT = 100

# most genes drawn in the annotation plots of the report: the bar plot shows the
# MAX_GENES_REPORT genes carrying the most kmers (or contigs) of a set
MAX_GENES_REPORT = 20

# most rules drawn in the resources page of the report: the bars show the MAX_RULES_REPORT
# rules that took the most time, and the MAX_RULES_REPORT that needed the most memory
MAX_RULES_REPORT = 25

# seed shared by every random draw of the workflow (split of k-mers into segments,
# segments plotted by PCADAPT/LFMM and analysed by SNMF): same data -> same segments
RANDOM_SEED = 42

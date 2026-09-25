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

# the manhattan sections of the PCADAPT and LFMM pages draw the first MAX_MANHATTAN_DIMENSIONS
# p-value columns (the phenotypes of LFMM, the components of PCADAPT). The others are in
# REPORT/MANIPULATION/manhattan_manipulation.qmd, which draws every one of them
MAX_MANHATTAN_DIMENSIONS = 2

# most rules drawn in the resources page of the report: the bars show the MAX_RULES_REPORT
# rules that took the most time, and the MAX_RULES_REPORT that needed the most memory
MAX_RULES_REPORT = 25

# a pairplot draws one panel per pair of variables of the phenotype file: past a few variables it
# is unreadable, and with a climatic file (the bioclim variables) it is slow enough to time the
# notebook out. Over MAX_PAIRPLOT_VARIABLES, only the correlation heatmap is drawn
MAX_PAIRPLOT_VARIABLES = 8

# the biplot of the phenotype PCA draws an arrow per variable and names the MAX_BIPLOT_LABELS
# with the longest one: every name of a climatic file would pile up on the arrows
MAX_BIPLOT_LABELS = 12

# kmers_jaccard.py compares the presence patterns of the kmers two by two. With n samples in a
# group there are at most 2^n patterns, so they are all compared as long as there are no more
# than JACCARD_PATTERN_LIMIT of them; over that, JACCARD_PAIRS pairs are drawn with RANDOM_SEED
JACCARD_PATTERN_LIMIT = 4096
JACCARD_PAIRS = 10_000_000

# seed shared by every random draw of the workflow (split of k-mers into segments,
# segments plotted by PCADAPT/LFMM and analysed by SNMF): same data -> same segments
RANDOM_SEED = 42

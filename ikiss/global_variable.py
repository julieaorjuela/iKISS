import sys
from pathlib import Path

DOCS = "https://forge.ird.fr/diade/iKISS/-/blob/master/README.rst"
url = "https://forge.ird.fr/diade/iKISS"

# Hack for build docs with unspecified path install
args = str(sys.argv)
if "sphinx" in args:
    KISS_PATH = Path("/Path/to/ikiss_install/")
else:
    KISS_PATH = Path(__file__).resolve().parent

KISS_CONTAINERS = KISS_PATH.joinpath("containers")
KISS_SNAKEFILE = KISS_PATH.joinpath("Snakefile")
KISS_MODE = KISS_PATH.joinpath(".mode.txt")
KISS_SCRIPTS = KISS_PATH.joinpath("snakemake_scripts")
KISS_PROFILE = KISS_PATH.joinpath("default_profile")
KISS_CONFIG_PATH = KISS_PATH.joinpath("install_files", "config.yaml")

KISS_TOOLS_PATH = KISS_PATH.joinpath("install_files", "tools_path.yaml")
KISS_USER_TOOLS_PATH = Path("~/.config/ikiss/tools_path.yaml").expanduser()
KISS_ARGS_TOOLS_PATH = Path("~/.config/ikiss/tools_path_args.yaml").expanduser()

KISS_CLUSTER_CONFIG = KISS_PROFILE.joinpath("cluster_config.yaml")
KISS_USER_CLUSTER_CONFIG = Path("~/.config/ikiss/cluster_config.yaml").expanduser()
KISS_ARGS_CLUSTER_CONFIG = Path("~/.config/ikiss/cluster_config_args.yaml").expanduser()

ALLOW_FASTQ_EXT = (".fastq", ".fq", ".fq.gz", ".fastq.gz")
ALLOW_MAPPING_MODE = ("bwa-aln", "bwa-mem2")

SINGULARITY_URL_FILES = [('https://itrop.ird.fr/ikiss_utilities/Singularity.ikiss_tools.sif',
              f'{KISS_PATH}/containers/Singularity.ikiss_tools.sif')]


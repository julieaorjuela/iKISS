import sys
from pathlib import Path

DOCS = "https://forge.ird.fr/diade/iKISS/-/blob/master/README.rst"
url = "https://forge.ird.fr/diade/iKISS"

# Hack for build docs with unspecified path install
args = str(sys.argv)
if "sphinx" in args:
    IKISS_PATH = Path("/Path/to/ikiss_install/")
else:
    IKISS_PATH = Path(__file__).resolve().parent

IKISS_CONTAINERS = IKISS_PATH.joinpath("containers")
IKISS_SNAKEFILE = IKISS_PATH.joinpath("Snakefile")
IKISS_MODE = IKISS_PATH.joinpath(".mode.txt")
IKISS_SCRIPTS = IKISS_PATH.joinpath("snakemake_scripts")
IKISS_PROFILE = IKISS_PATH.joinpath("default_profile")
IKISS_CONFIG_PATH = IKISS_PATH.joinpath("install_files", "config.yaml")

IKISS_TOOLS_PATH = IKISS_PATH.joinpath("install_files", "tools_path.yaml")
IKISS_USER_TOOLS_PATH = Path("~/.config/ikiss/tools_path.yaml").expanduser()
IKISS_ARGS_TOOLS_PATH = Path("~/.config/ikiss/tools_path_args.yaml").expanduser()

IKISS_CLUSTER_CONFIG = IKISS_PROFILE.joinpath("cluster_config.yaml")
IKISS_USER_CLUSTER_CONFIG = Path("~/.config/ikiss/cluster_config.yaml").expanduser()
IKISS_ARGS_CLUSTER_CONFIG = Path("~/.config/ikiss/cluster_config_args.yaml").expanduser()

ALLOW_FASTQ_EXT = (".fastq", ".fq", ".fq.gz", ".fastq.gz")
ALLOW_MAPPING_MODE = ("bwa-aln", "bwa-mem2")

SINGULARITY_URL_FILES = [('https://itrop.ird.fr/ikiss_utilities/Singularity.ikiss_tools.sif',
              f'{IKISS_PATH}/containers/Singularity.ikiss_tools.sif')]


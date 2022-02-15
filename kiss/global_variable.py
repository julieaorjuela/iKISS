import sys
from pathlib import Path

#TODO : links
DOCS = "https://kiss.readthedocs.io/en/latest/"
url = "https://github.com/SouthGreenPlatform/kiss"

# Hack for build docs with unspecified path install
args = str(sys.argv)
if "sphinx" in args:
    KISS_PATH = Path("/Path/to/kiss_install/")
else:
    KISS_PATH = Path(__file__).resolve().parent

KISS_CONTAINERS = KISS_PATH.joinpath("containers")
KISS_SNAKEFILE = KISS_PATH.joinpath("Snakefile")
KISS_MODE = KISS_PATH.joinpath(".mode.txt")
KISS_SCRIPTS = KISS_PATH.joinpath("snakemake_scripts")
KISS_PROFILE = KISS_PATH.joinpath("default_profile")
KISS_CONFIG_PATH = KISS_PATH.joinpath("install_files", "config.yaml")

KISS_TOOLS_PATH = KISS_PATH.joinpath("install_files", "tools_path.yaml")
KISS_USER_TOOLS_PATH = Path("~/.config/kiss/tools_path.yaml").expanduser()
KISS_ARGS_TOOLS_PATH = Path("~/.config/kiss/tools_path_args.yaml").expanduser()

KISS_CLUSTER_CONFIG = KISS_PROFILE.joinpath("cluster_config.yaml")
KISS_USER_CLUSTER_CONFIG = Path("~/.config/kiss/cluster_config.yaml").expanduser()
KISS_ARGS_CLUSTER_CONFIG = Path("~/.config/kiss/cluster_config_args.yaml").expanduser()

ALLOW_FASTQ_EXT = (".fastq", ".fq", ".fq.gz", ".fastq.gz")

SINGULARITY_URL_FILES = [('https://itrop.ird.fr/kiss_utilities/Singularity.kiss_tools.sif',
              f'{KISS_PATH}/containers/Singularity.kiss_tools.sif')]

#https://itrop.ird.fr/kiss_utilities/Singularity.kiss_tools.sif
#10.4.91.184/kiss_utilities/Singularity.kiss_tools.sif
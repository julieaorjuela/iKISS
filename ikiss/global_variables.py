from pathlib import Path
DOCS = "https://forge.ird.fr/diade/iKISS/-/blob/master/README.rst"
GIT_URL = "https://forge.ird.fr/diade/iKISS"

INSTALL_PATH = Path(__file__).resolve().parent
IKISS_PATH = Path(__file__).resolve().parent
IKISS_CONTAINERS = INSTALL_PATH.joinpath("containers")
IKISS_SNAKEFILE = INSTALL_PATH.joinpath("Snakefile")
IKISS_MODE = INSTALL_PATH.joinpath(".mode.txt")
IKISS_SCRIPTS = INSTALL_PATH.joinpath("snakemake_scripts")
IKISS_PROFILE = INSTALL_PATH.joinpath("default_profile")
IKISS_CONFIG_PATH = INSTALL_PATH.joinpath("install_files", "config.yaml")

IKISS_TOOLS_PATH = INSTALL_PATH.joinpath("install_files", "tools_path.yaml")
IKISS_USER_TOOLS_PATH = Path("~/.config/ikiss/tools_path.yaml").expanduser()
IKISS_ARGS_TOOLS_PATH = Path("~/.config/ikiss/tools_path_args.yaml").expanduser()

IKISS_CLUSTER_CONFIG = IKISS_PROFILE.joinpath("cluster_config.yaml")
IKISS_USER_CLUSTER_CONFIG = Path("~/.config/ikiss/cluster_config.yaml").expanduser()
IKISS_ARGS_CLUSTER_CONFIG = Path("~/.config/ikiss/cluster_config_args.yaml").expanduser()

ALLOW_FASTQ_EXT = (".fastq", ".fq", ".fq.gz", ".fastq.gz")
ALLOW_MAPPING_MODE = ("bwa-aln", "bwa-mem2")

SINGULARITY_URL_FILES = [('https://itrop.ird.fr/kiss_utilities/Singularity.kiss_tools.sif',
              f'{INSTALL_PATH}/containers/Singularity.kiss_tools.sif')]

DATATEST_URL_FILES = ("DATATEST.zip", "https://itrop.ird.fr/ikiss_utilities/DATATEST.zip")

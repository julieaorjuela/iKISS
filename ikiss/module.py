#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from pathlib import Path
from snakemake.logging import logger
from snakemake.utils import validate
from snakemake.io import load_configfile
import yaml
from collections import OrderedDict
import pprint
import re
import ikiss
import click
from ikiss.global_variable import *
from ikiss.usefull_function import get_install_mode

# NOTE : module.py module was copied and adapt to KisS from the CulebrONT pipeline project https://culebront-pipeline.readthedocs.io/en/latest/


def get_install_mode():
    """detect install mode"""
    if IKISS_MODE.exists():
        return IKISS_MODE.open("r").readline().strip()
    else:
        return "notInstall"

def get_last_version():
    """Function for know the last version of ikiss in website

    Returns:
        note: message if new version avail on the website

    Examples:
        >>> mess = get_last_version()
        >>> print(mess)
            Documentation avail at: https://ikiss.readthedocs.io/en/latest
            NOTE: The Latest version of ikiss 1.3.0 is available at https://github.com/SouthGreenPlatform/ikiss/releases
    """
    try:
        from urllib.request import urlopen
        from re import search
        HTML = urlopen("https://github.com/SouthGreenPlatform/ikiss/tags").read().decode('utf-8')
        lastRelease = search('/SouthGreenPlatform/ikiss/releases/tag/.*', HTML).group(0).split("/")[-1].split('"')[0]
        epilogTools = ""
        if ikiss.__version__ != lastRelease:
            if lastRelease < ikiss.__version__:
                epilogTools = click.style("\n    ** NOTE: This iKISS version is higher than the production version, you are using a dev version\n", fg="yellow", bold=True)
            elif lastRelease > ikiss.__version__:
                epilogTools = click.style(f"\n    NOTE: The Latest version of iKISS {lastRelease} is available at https://github.com/SouthGreenPlatform/ikiss/releases\n",
                    fg="yellow", underline=True)
        return epilogTools
    except Exception as e:
        epilogTools = click.style(f"\n    ** ENABLE TO GET LAST VERSION, check internet connection\n{e}\n", fg="red")
        return epilogTools


def get_version(iKISS):
    """Read VERSION file to know current version

    Arguments:
        iKISS (path): Path to ikiss install

    Returns:
        version: actual version read on the VERSION file

    Examples:
        >>> version = get_version("/path/to/install/ikiss")
        >>> print(version)
            1.3.0
    """
    with open(Path(iKISS).joinpath("VERSION"), 'r') as version_file:
        return version_file.readline().strip()


def get_dir(path):
    """List of directory included on folder"""
    return [elm.name for elm in Path(path).glob("*") if elm.is_dir()]


def get_files_ext(path, extensions, add_ext=True):
    """List of files with specify extension included on folder

    Arguments:
        path (str): a path to folder
        extensions (list or tuple): a list or tuple of extension like (".py")
        add_ext (bool): if True (default), file have extension

    Returns:
        :class:`list`: List of files name with or without extension , with specify extension include on folder
        :class:`list`: List of  all extension found

    Examples:
        >>> version = get_version("/path/to/install/ikiss")
        >>> print(version)
            1.3.0
     """
    if not (extensions, (list, tuple)) or not extensions:
        raise ValueError(f'ERROR iKISS: "extensions" must be a list or tuple not "{type(extensions)}"')
    tmp_all_files = []
    all_files = []
    files_ext = []
    for ext in extensions:
        tmp_all_files.extend(Path(path).glob(f"**/*{ext}"))

    for elm in tmp_all_files:
        ext = "".join(elm.suffixes)
        if ext not in files_ext:
            files_ext.append(ext)
        if add_ext:
            all_files.append(elm.as_posix())
        else:
            if len(elm.suffixes) > 1:

                all_files.append(Path(elm.stem).stem)
            else:
                all_files.append(elm.stem)
    return all_files, files_ext


def convert_genome_size(size):
    mult = dict(K=10 ** 3, M=10 ** 6, G=10 ** 9, T=10 ** 12, N=1)
    search = re.search(r'^(\d+\.?\d*)\s*(.*)$', size)
    if not search or len(search.groups()) != 2:
        raise ValueError(
            f"CONFIG FILE CHECKING FAIL : not able to convert genome size please only use int value with{' '.join(mult.keys())} upper or lower, N or empty is bp size")
    else:
        value, unit = search.groups()
        if not unit:
            return int(value)
        elif unit and unit.upper() not in mult.keys():
            raise ValueError(
                f"CONFIG FILE CHECKING FAIL : '{unit}' unit value not allow or not able to convert genome size please only use int value with{' '.join(mult.keys())} upper or lower, N or empty is bp size")
        else:
            return int(float(value) * mult[unit.upper()])


def get_files_ext(path, extensions, add_ext=True):
    """List of files with specify extension included on folder

    Arguments:
        path (str): a path to folder
        extensions (list or tuple): a list or tuple of extension like (".py")
        add_ext (bool): if True (default), file have extension

    Returns:
        :class:`list`: List of files name with or without extension , with specify extension include on folder
        :class:`list`: List of  all extension found

     """
    if not (extensions, (list, tuple)) or not extensions:
        raise ValueError(f'ERROR : "extensions" must be a list or tuple not "{type(extensions)}"')
    tmp_all_files = []
    all_files = []
    files_ext = []
    for ext in extensions:
        tmp_all_files.extend(Path(path).glob(f"**/*{ext}"))

    for elm in tmp_all_files:
        ext = "".join(elm.suffixes)
        if ext not in files_ext:
            files_ext.append(ext)
        if add_ext:
            all_files.append(elm.as_posix())
        else:
            if len(elm.suffixes) > 1:

                all_files.append(Path(elm.stem).stem)
            else:
                all_files.append(elm.stem)
    return all_files, files_ext


class iKISS(object):
    """
    class ikiss creates an object with fastq atributes and self functions (adapted from CulebrONT)
    """

    def __init__(self, workflow, config, ikiss_path):
        self.snakefile = workflow.snakefile
        if not workflow.overwrite_configfiles:
            raise ValueError("ERROR : You need to use --configfile option to snakemake command line")
        else:
            self.path_config = workflow.overwrite_configfiles[0]
        self.cluster_config = workflow.overwrite_clusterconfig
        self.tools_config = load_configfile(ikiss_path.joinpath("tools_path.yaml"))

        # --- Verification Configuration Files --- #
        self.config = config
        self.fastq_files_list = []
        self.fastq_files_ext = []
        self.fastq_names_list = []
        self.fastq_gzip = None
        self.ref = None
        self.samples = {}
        self.phenotype = {}
        self.mapping_mode = 'bwa-aln'

        self.forward = ""
        self.reverse = ""

        self.use_env_modules = workflow.use_env_modules
        self.use_conda = workflow.use_conda
        self.use_singularity = workflow.use_singularity

        self.__check_config_dic()
        self.__split_illumina()

        # checked config.yaml:
        self.write_config(f"{self.config['DATA']['OUTPUT']}/config_corrected.yaml")

        # using schemas to check mandatory value from yaml format
        # try:
        #     validate(self.config, ikiss_path.joinpath("schemas/config.schema.yaml").resolve().as_posix())
        # except Exception as e:
        #     raise ValueError(
        #         f"{e}\n\nCONFIG FILE CHECKING STRUCTURE FAIL : you need to verify {self.path_config} KEYS:VALUES: {str(e)[30:76]}\n")

    def __split_illumina(self):
        forward = []
        reverse = []
        for fastq in self.fastq_files_list:
            if '_R1' in fastq:
                forward.append(fastq)
            elif '_1' in fastq:
                forward.append(fastq)
            elif '_R2' in fastq:
                reverse.append(fastq)
            elif '_2' in fastq:
                reverse.append(fastq)
        return forward, reverse


    def get_config_value(self, section, key, subsection=None, type_value=None):
        # TODO add type_value to load a good type
        if subsection:
            return self.config[section][subsection][key]
        else:
            return self.config[section][key]

    def set_config_value(self, section, key, value, subsection=None):
        if subsection:
            self.config[section][subsection][key] = value
        else:
            self.config[section][key] = value

    def write_config(self, path):
        p = Path(path).parent
        p.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as config_open:
            config_open.write(self.export_use_yaml)

    @property
    def export_use_yaml(self):
        """Use to print a dump config.yaml with corrected parameters"""

        def represent_dictionary_order(self, dict_data):
            return self.represent_mapping('tag:yaml.org,2002:map', dict_data.items())

        def setup_yaml():
            yaml.add_representer(OrderedDict, represent_dictionary_order)

        setup_yaml()
        return yaml.dump(self.config, default_flow_style=False, sort_keys=False, indent=4)

    def __check_dir(self, section, key, mandatory=[], subsection=None):
        """Check if path is a directory if not empty
            resolve path on config

        Arguments:
            section (str): the first level on config.yaml
            key (str): the final level on config.yaml
            mandatory (list tuple): a list or tuple with tools want mandatory info
            subsection (str): the second level on config.yaml (ie 3 level)
        Returns:
            :class:`list`: List of files name with or without extension , with specify extension include on folder
            :class:`list`: List of all extension found
        Raises:
            NotADirectoryError: If config.yaml data `path` does not exist.
        """
        path_value = self.get_config_value(section=section, key=key, subsection=subsection)
        if path_value:
            path = Path(path_value).resolve().as_posix() + "/"
            if (not Path(path).exists() or not Path(path).is_dir()) and key not in ["OUTPUT"]:
                raise NotADirectoryError(
                    f'CONFIG FILE CHECKING FAIL : in the "{section}" section, {f"subsection {subsection}" if subsection else ""}, {key} directory "{path}" {"does not exist" if not Path(path).exists() else "is not a valid directory"}')
            else:
                self.set_config_value(section, key, path, subsection)
        elif len(mandatory) > 0:
            raise NotADirectoryError(
                f'CONFIG FILE CHECKING FAIL : in the "{section}" section, {f"subsection {subsection}" if subsection else ""}, {key} directory "{path_value}" {"does not exist" if not Path(path_value).exists() else "is not a valid directory"} but is mandatory for tool: {" ".join(mandatory)}')

    def __check_file(self, section, key, mandatory=[], subsection=None):
        """Check if path is a file if not empty
        :return absolute path file"""
        path_value = self.get_config_value(section=section, key=key, subsection=subsection)
        path = Path(path_value).resolve().as_posix()
        if path_value != "":
            if not Path(path).exists() or not Path(path).is_file():
                raise FileNotFoundError(
                    f'CONFIG FILE CHECKING FAIL : in the {section} section, {f"subsection {subsection}" if subsection else ""}, {key} file "{path}" {"does not exist" if not Path(path).exists() else "is not a valid file"}')
            else:
                self.set_config_value(section, key, path, subsection)
        elif len(mandatory) > 0:
            raise FileNotFoundError(
                f'CONFIG FILE CHECKING FAIL : in the "{section}" section, {f"subsection {subsection} " if subsection else ""}, {key} file "{path_value}" {"does not exist" if not Path(path_value).exists() else "is not a valid file"} but is mandatory for tool: {" ".join(mandatory)}')





    def __check_config_dic(self):
        """Configuration file checking"""

        self.tools_activated = self.__build_tools_activated("WORKFLOW", ("KMERS_MODULE", "PCADAPT", "LFMM", "MAPPING", "ASSEMBLY"), True)

        # check mandatory directory
        self.__check_dir(section="DATA", key="OUTPUT")
        self.__check_dir(section="DATA", key="FASTQ")


        def get_mapping_mode(self, list):
            if self in list:
                #print (self)
                return self
            else:
                raise ValueError(
                    f"CONFIG FILE CHECKING FAIL : you need to chose between {ALLOW_MAPPING_MODE} in MAPPING mode !")

        def get_dico_samples_and_pop(self, path):
            # check of header
            infile = open(path, 'r')
            if not 'accession_id\tphenotype_value' in infile.readline():
                raise ValueError(
                    f"SAMPLES FILE CHECKING FAIL : Please add accession_id\tphenotype_value in SAMPLES tabulated header !")
            infile.close()
            # populating self.samples
            with open(path, "r") as samples_open:
                for line in samples_open:
                    if not 'accession_id' in line:
                        key, value = line.strip().split('\t')
                        self.samples[key] = value
            #print ("SAMPLES")
            #print(self.samples)
            return self.samples


        def get_dico_phenotype_and_pop(self, path):
            # check of header
            infile = open(path, 'r')
            if not 'accession_id\tgroup' in infile.readline():
                raise ValueError(
                    f"PHENOTYPE_FILE CHECKING FAIL : Please add accession_id\tgroup in PHENOTYPE_FILE tabulated header !")
            infile.close()
            # populating self.samples
            with open(path, "r") as phenotype_open:
                for line in phenotype_open:
                    if not 'accession_id' in line:
                        key, *value = line.strip().split('\t')
                        self.phenotype[key] = value
            #print("PHENO")
            #print(self.phenotype)
            return self.phenotype


        # pick fastq and extension
        self.fastq_files_list, fastq_files_list_ext = get_files_ext(self.get_config_value(section='DATA', key='FASTQ'), ALLOW_FASTQ_EXT)
        if not self.fastq_files_list:
            raise ValueError(
                f"CONFIG FILE CHECKING FAIL : you need to append at least on fastq with extension on {ALLOW_FASTQ_EXT}")
        # check if all fastq have the same extension
        if len(fastq_files_list_ext) > 1:
            raise ValueError(
                f"CONFIG FILE CHECKING FAIL : Please use only the same format for assembly FASTQ data, not: {fastq_files_list_ext}")
        else:
            self.fastq_files_ext = fastq_files_list_ext[0]
        # check if fastq are gzip
        if "gz" in self.fastq_files_ext:
            self.fastq_gzip = True

        self.forward, self.reverse = self.__split_illumina()

        self.mapping_mode = get_mapping_mode(self.config['PARAMS']['MAPPING']['MODE'], ALLOW_MAPPING_MODE)

        # get dico with samples names as key and population as value.
        self.samples = get_dico_samples_and_pop(self, self.get_config_value(section='PARAMS', subsection='PCADAPT', key='SAMPLES'))
        self.phenotype = get_dico_phenotype_and_pop(self, self.get_config_value(section='PARAMS', subsection='LFMM', key='PHENOTYPE_FILE'))

        # get samples name from reads files
        for elem in self.fastq_files_list:
            if '_R1' in elem :
                fastq_name = Path(elem).stem.split('_R1')[0]
                self.fastq_names_list.append(fastq_name)
            if '_1' in elem or '_1' in elem:
                fastq_name = Path(elem).stem.split('_1')[0]
                self.fastq_names_list.append(fastq_name)


        # comparing names from reads and names from samples.txt given by user
        if sorted(self.fastq_names_list) != sorted(list(self.samples.keys())) :
            #print(sorted(self.fastq_names_list))
            #print(sorted(list(self.samples.keys())))
            print ("samples in FASTQ but not in SAMPLES")
            print(set(sorted(self.fastq_names_list)) - set(sorted(list(self.samples.keys()))))
            print ("samples in SAMPLES but not in FASTQ")
            print(set(sorted(list(self.samples.keys()))) - set(sorted(self.fastq_names_list)))
            raise ValueError(f"CONFIG FILE CHECKING ERROR : FASTQ names and SAMPLES names are differents. Please check your samples file !")
            # @seb ? raise ValueError(f"Invalid argument `key_value_pairs`! SAMPLES file is corrupted, use only tabulations, don't put a header in SAMPLES file")

        # comparing names from reads and names from phenotype.txt given by user
        if sorted(self.fastq_names_list) != sorted(list(self.phenotype.keys())) :
            #print(sorted(self.fastq_names_list))
            #print(sorted(list(self.phenotype.keys())))
            print ("samples in FASTQ but not in PHENOTYPE")
            print(set(sorted(self.fastq_names_list)) - set(sorted(list(self.phenotype.keys()))))
            print ("samples in SAMPLES but not in PHENOTYPE")
            print(set(sorted(list(self.phenotype.keys()))) - set(sorted(self.fastq_names_list)))
            raise ValueError(f"CONFIG FILE CHECKING ERROR : FASTQ names and PHENOTYPE names are differents. Please check your phenotype file !")
            # @seb ? raise ValueError(f"Invalid argument `key_value_pairs`! SAMPLES file is corrupted, use only tabulations, don't put a header in SAMPLES file")


        # kmers_module is obligatory and has to be activate,
        if not bool(self.config['WORKFLOW']['KMERS_MODULE']):
            raise ValueError(
                f"CONFIG FILE CHECKING ERROR : KMERS_MODULE is the minimal step you need to activate in the configuration file !! \n")

        # if mapping is true pcadapt or lfmm has to be activated
        if not self.config['WORKFLOW']['PCADAPT'] and not self.config['WORKFLOW']['LFMM'] and self.config['WORKFLOW']['MAPPING']:
            raise ValueError(
                f"CONFIG FILE CHECKING ERROR : MAPPING is irrelevant if you have not activated PCADAPT or LFMM !! \n")


        # check if reference is given by user if mapping is activate
        if self.config['WORKFLOW']['MAPPING']:
            self.__check_file(section="PARAMS", subsection="MAPPING", key="REF", mandatory=['MAPPING'])

        # check if phenotype file is correct if LFMM is activated
        if self.config['WORKFLOW']['LFMM']:
            self.__check_file(section="PARAMS", subsection='LFMM', key="PHENOTYPE_FILE", mandatory=['LFMM'])
            if not int(self.config['PARAMS']['PCADAPT']['K']):
                # TODO: je n'arrive pas a recuperer le bon error du raise
                raise TypeError(
                    f"CONFIG FILE CHECKING ERROR :  PARAMS/LFMM/K is not a integer !! \n")

        # check if samples file is correct if PCADAPT is activated
        if self.config['WORKFLOW']['PCADAPT']:
            self.__check_file(section="PARAMS", subsection="PCADAPT", key="SAMPLES", mandatory=['PCADAPT'])
            if type(self.config['PARAMS']['PCADAPT']['K']) is not int:
                raise TypeValue (
                    f"CONFIG FILE CHECKING ERROR :  PARAMS/PCADAPT/K is not a integer !! \n")


    def __check_tools_config(self, tool, mandatory=[]):
        """Check if path is a file if not empty
        :return absolute path file"""
        tool_OK = False
        def check_singularity(tool):
            section = "SINGULARITY"
            path_file = self.tools_config[section][tool]
            path_file = eval(f"f'{path_file}'")
            path = Path(path_file).resolve().as_posix()
            if path and path_file:
                if not Path(path).exists() or not Path(path).is_file():
                    raise FileNotFoundError(
                        f'CONFIG FILE CHECKING FAIL : please check tools_config.yaml in the {section} section, {tool} file "{path}" {"does not exist" if not Path(path).exists() else "is not a valid file"}')
                else:
                    self.tools_config[section][tool] = path

        # If only singularity tools
        if not self.use_env_modules and self.use_singularity:
            # check_singularity("REPORT")     # check singularity image for Report
            check_singularity("TOOLS")      # check singularity image for conda (contains a lot of conda envs)
            tool_OK = True

        # If only envmodule
        if self.use_env_modules and not self.use_singularity:
            envmodule_key = self.tools_config["ENVMODULE"][tool]
            if not envmodule_key:
                raise ValueError(
                    f'CONFIG FILE CHECKING FAIL : please check tools_config.yaml in the "ENVMODULE" section, {tool} is empty')
            tool_OK = True

        # If envmodule and singularity
        if self.use_env_modules and self.use_singularity:
            raise ValueError(
                f"CONFIG FILE CHECKING FAIL : Use env-module or singularity but don't mix them")

        if len(mandatory) > 0 and not tool_OK:
            raise FileNotFoundError(
                f'CONFIG FILE CHECKING FAIL : please check tools_config.yaml in the  {tool} params, please append Singularity or module load, is mandatory for tool: {" ".join(mandatory)}')


    def __build_tools_activated(self, key, allow, mandatory=False):
        tools_activate = []
        for tool, activated in self.config[key].items():
            if tool in allow:
                boolean_activated = self.__var_2_bool(key, tool, activated)
                if boolean_activated:
                    tools_activate.append(tool)
                    self.config[key][tool] = boolean_activated
                    self.__check_tools_config(tool, [tool])
            else:
                raise ValueError(f'CONFIG FILE CHECKING FAIL : {key} {tool} not allow on iKISS"')
        if len(tools_activate) == 0 and mandatory:
            raise ValueError(f"CONFIG FILE CHECKING FAIL : you need to set True for at least one {key} from {allow}")
        return tools_activate


    def __var_2_bool(self, key, tool, to_convert):
        """convert to boolean"""
        if isinstance(type(to_convert), bool):
            return to_convert
        elif f"{to_convert}".lower() in ("yes", "true", "t"):
            return True
        elif f"{to_convert}".lower() in ("no", "false", "f"):
            return False
        else:
            raise TypeError(
                f'CONFIG FILE CHECKING FAIL : in the "{key}" section, "{tool}" key: "{to_convert}" is not a valide boolean')


    def __repr__(self):
        return f"{self.__class__}({pprint.pprint(self.__dict__)})"

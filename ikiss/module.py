#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re
import yaml
from .global_variables import *
from snakecdysis import *

# a number as R reads it, dot decimal
NUMBER = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")

class IKISS(SnakEcdysis):
    """
    class IKISS creates an object with fastq attributes and self functions (adapted from CulebrONT)
    """
    def __init__(self, dico_tool, workflow, config):
        super().__init__(**dico_tool, workflow=workflow, config=config)
        self.workflow = workflow
        self.config = config
        self.fastq_files_list = []
        self.fastq_files_ext = []
        self.fastq_names_list = []
        self.fastq_gzip = None
        self.ref = None
        self.samples = {}
        self.phenotype = {}
        self.phenotype_header = []
        self.lfmm_samples = []
        # samples_summary.yaml: how many samples each module really uses
        self.samples_summary = {}
        self.mapping_mode = 'bwa-aln'
        self.method = []
        self.diversity_method = []
        self.sex_column = None
        self.climate_models = {}
        # groups of SAMPLES_FILE whose kmer sharing is computed apart (SHARING_BY_GROUP)
        self.sharing_groups = []
        self.times_div = 1
        self.times_pcadapt=1
        self.times_lfmm=1
        self.mode = 'apptainer'

        self.forward = ""
        self.reverse = ""

        #self.use_env_modules = workflow.use_env_modules
        #self.use_conda = workflow.use_conda
        #self.use_apptainer = workflow.use_apptainer

        self.__check_config_dic()
        self.__split_illumina()

        # checked config.yaml:
        self.write_config(f"{self.config['DATA']['OUTPUT']}/config_corrected.yaml")
        # always written, the report rules take it as an input
        with open(f"{self.config['DATA']['OUTPUT']}/samples_summary.yaml", "w") as summary:
            yaml.safe_dump(self.samples_summary, summary, sort_keys=False)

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

    def __check_sharing_by_group(self):
        """the groups of SAMPLES_FILE that get their own kmer sharing (PARAMS/KMERS_MODULE/SHARING_BY_GROUP)"""
        params = self.config['PARAMS']['KMERS_MODULE']
        # false when missing, so an older config runs as before
        sharing_by_group = params.get('SHARING_BY_GROUP', False)
        if not isinstance(sharing_by_group, bool):
            raise TypeError(
                f"CONFIG FILE CHECKING ERROR : PARAMS/KMERS_MODULE/SHARING_BY_GROUP is true or false, not {sharing_by_group} !! \n")
        params['SHARING_BY_GROUP'] = sharing_by_group
        if not sharing_by_group:
            return
        mac = int(params['MAC'])
        sizes = {}
        for group in self.samples.values():
            sizes[group] = sizes.get(group, 0) + 1
        # the group is a wildcard and a directory name
        for group in sizes:
            if not re.fullmatch(r'[\w.+-]+', group):
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : group '{group}' of SAMPLES_FILE holds characters a directory name cannot, needed by SHARING_BY_GROUP !! \n")
        # under MAC samples no kmer can be shared inside the group
        kept = {group: size for group, size in sorted(sizes.items()) if size >= mac}
        left_out = {group: f"{size} samples, fewer than MAC ({mac})"
                    for group, size in sorted(sizes.items()) if size < mac}
        if len(kept) < 2:
            left_out.update({group: f"fewer than two groups of at least MAC ({mac}) samples" for group in kept})
            kept = {}
        for group, reason in left_out.items():
            print(f"WARNING : group {group} left out of the kmer sharing by group: {reason}")
        self.sharing_groups = list(kept)
        self.samples_summary['SHARING_BY_GROUP'] = {'groups': kept, 'left_out': left_out}

    def __check_config_dic(self):
        """Configuration file checking"""
        self.tools_activated = self.__build_tools_activated("WORKFLOW", ("KMERS_MODULE", "PCA", "SNMF", "PCADAPT", "LFMM", "MAPPING_KMERS", "ASSEMBLY_KMERS", 'INTERSECT', 'DIAMOND', 'SEX_DETECTION', 'GENOME_OFFSET'), True)

        # check mandatory directory
        self.check_dir_or_string(level1="DATA", level2="OUTPUT")
        self.check_dir_or_string(level1="DATA", level2="FASTQ")

        def get_mapping_mode(self, list):
            if self in list:
                #print (self)
                return self
            else:
                raise ValueError(
                    f"CONFIG FILE CHECKING FAIL : you need to chose between {ALLOW_MAPPING_MODE} in MAPPING_KMERS mode !")

        def get_dico_samples_and_pop(self, path):
            # check of header
            infile = open(path, 'r')
            if not 'accession_id\tgroup' in infile.readline():
                raise ValueError(
                    f"SAMPLES FILE CHECKING FAIL : Please add accession_id\tgroup in SAMPLES tabulated header !")
            infile.close()
            # populating self.samples. The group is a label of iKISS and may be anything: the
            # checkpoint kmers_table_to_bed numbers them for the tool, which reads them as floats
            with open(path, "r") as samples_open:
                for line in samples_open:
                    if not 'accession_id' in line:
                        key, value = line.strip().split('\t')
                        self.samples[key] = value
            return self.samples

        def get_climate_models(self, path):
            """read the manifest of the climate scenarios: one line per model, with the paths of
            the reference, past and future climate files. Relative paths are read next to the
            manifest, so a directory of climate data can be moved as a whole. The past cell may be
            empty (WorldClim CMIP6 has no past per model): that scenario then has no past."""
            manifest_dir = Path(path).resolve().parent
            with open(path, "r") as manifest:
                header = manifest.readline().strip().split('\t')
                expected = ["model", "reference", "past", "future"]
                if header[:4] != expected:
                    raise ValueError(
                        f"CLIMATE_FILE CHECKING FAIL : the header of {path} must be {expected} (tabulated), found {header} !!")
                for line in manifest:
                    if not line.strip():
                        continue
                    model, *files = line.strip().split('\t')[:4]
                    if model in self.climate_models:
                        raise ValueError(
                            f"CLIMATE_FILE CHECKING FAIL : the model '{model}' is on several lines of {path} !!")
                    if len(files) < 3:
                        raise ValueError(
                            f"CLIMATE_FILE CHECKING FAIL : the model '{model}' needs the columns reference, past and future (past may be empty) in {path} !!")
                    scenario = {"past": None}
                    for name, climate_file in zip(("reference", "past", "future"), files):
                        climate_file = climate_file.strip()
                        if name == "past" and not climate_file:
                            continue
                        if not climate_file:
                            raise ValueError(
                                f"CLIMATE_FILE CHECKING FAIL : the {name} climate of the model '{model}' is empty in {path} !!")
                        climate_path = Path(climate_file)
                        if not climate_path.is_absolute():
                            climate_path = manifest_dir / climate_path
                        if not climate_path.exists():
                            raise ValueError(
                                f"CLIMATE_FILE CHECKING FAIL : the {name} climate of the model '{model}' is not a file: {climate_path} !!")
                        scenario[name] = f"{climate_path.resolve()}"
                    self.climate_models[model] = scenario
            if not self.climate_models:
                raise ValueError(f"CLIMATE_FILE CHECKING FAIL : no model in {path} !!")

            # the reference gives the accessions, the climatic variables and the coordinates of the map
            for model, scenario in self.climate_models.items():
                with open(scenario["reference"], "r") as reference:
                    columns = [column.strip().strip('"').lower() for column in reference.readline().split(',')]
                    if 'accession' not in columns:
                        raise ValueError(
                            f"CLIMATE_FILE CHECKING FAIL : the reference climate of the model '{model}' has no accession column !!")
                    accessions = {line.split(',')[columns.index('accession')].strip().strip('"')
                                  for line in reference if line.strip()}
                for coordinate in (("lat", "latitude"), ("lon", "long", "longitude")):
                    if not set(coordinate) & set(columns):
                        raise ValueError(
                            f"CLIMATE_FILE CHECKING FAIL : the reference climate of the model '{model}' has no {coordinate[0]} column !!")
                # not an error: a sample without climate is dropped from the offset of that model
                without_climate = [sample for sample in self.samples if sample not in accessions]
                if without_climate:
                    print(f"WARNING : {len(without_climate)} samples are absent from the "
                          f"reference climate of the model '{model}' and will be left out of its genome offset: "
                          f"{without_climate}")
                self.samples_summary.setdefault('GENOME_OFFSET', {})[model] = {
                    'samples': len(self.samples) - len(without_climate),
                    'left_out': {sample: "absent from the reference climate" for sample in without_climate}}
            return self.climate_models

        def get_dico_phenotype_and_pop(self, path):
            with open(path, "r") as phenotype_open:
                # rstrip('\n'), not strip(): strip() eats the empty cells at the end of a line
                header = [name.strip() for name in phenotype_open.readline().rstrip('\n').split('\t')]
                if header[0] != 'accession_id':
                    raise ValueError(
                        f"PHENOTYPE_FILE CHECKING FAIL : the first column of the PHENOTYPE_FILE tabulated header must be accession_id, found: {header[0]} !")
                self.phenotype_header = header
                for number, line in enumerate(phenotype_open, start=2):
                    if not line.strip():
                        continue
                    fields = [field.strip() for field in line.rstrip('\n').split('\t')]
                    if len(fields) > len(header):
                        raise ValueError(
                            f"PHENOTYPE_FILE CHECKING FAIL : line {number} of {path} has {len(fields)} fields for {len(header)} columns !")
                    # a short line ends with empty cells
                    self.phenotype[fields[0]] = fields[1:] + [''] * (len(header) - len(fields))
            return self.phenotype

        # pick fastq and extension
        self.fastq_files_list, fastq_files_list_ext = get_files_ext(self.get_config_value(level1='DATA', level2='FASTQ'), ALLOW_FASTQ_EXT)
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

        self.mapping_mode = get_mapping_mode(self.config['PARAMS']['MAPPING_KMERS']['MODE'], ALLOW_MAPPING_MODE)

        # get methods 
        for ele in AVAIL_METHOD:
            if ele in self.tools_activated:
                self.method.append(ele)

        if 'SNMF' in self.tools_activated:
            self.diversity_method.append('SNMF')

        # get samples name from reads files
        for elem in self.fastq_files_list:
            if '_R1' in elem :
                fastq_name = Path(elem).stem.split('_R1')[0]
                self.fastq_names_list.append(fastq_name)
            if '_1' in elem :
                fastq_name = Path(elem).stem.split('_1')[0]
                self.fastq_names_list.append(fastq_name)


        # kmers_module is obligatory and has to be activated,
        if not bool(self.config['WORKFLOW']['KMERS_MODULE']):
            raise ValueError(
                f"CONFIG FILE CHECKING ERROR : KMERS_MODULE is the minimal step you need to activate in the configuration file !! \n")

        # if mapping is true pcadapt or lfmm has to be activated
        if not self.config['WORKFLOW']['PCADAPT'] and not self.config['WORKFLOW']['LFMM'] and not self.config['WORKFLOW']['KMERS_MODULE'] and self.config['WORKFLOW']['MAPPING_KMERS']:
            raise ValueError(
                f"CONFIG FILE CHECKING ERROR : MAPPING_KMERS is irrelevant if you have not activated PCADAPT or LFMM !! \n")

        if self.config['WORKFLOW']['KMERS_MODULE'] and not self.config['WORKFLOW']['PCADAPT'] and not self.config['WORKFLOW']['LFMM']:
                if self.config['WORKFLOW']['INTERSECT'] and not self.config['WORKFLOW']['MAPPING_KMERS']:
                    raise ValueError(
                        f"CONFIG FILE CHECKING ERROR : INTERSECT is irrelevant if you have not activated MAPPING_KMERS when you are in KMERS_MODULE only (not methods) !!\n")

        # if intersect is true, mapping or assembly of kmers have to be activated
        if self.config['WORKFLOW']['INTERSECT'] and not self.config['WORKFLOW']['ASSEMBLY_KMERS'] and not self.config['WORKFLOW']['MAPPING_KMERS']:
           raise ValueError(
               f"CONFIG FILE CHECKING ERROR : INTERSECT is irrelevant if you have not activated MAPPING_KMERS or ASSEMBLY_KMERS !!\n")

        # check if reference is given by user if mapping is activated
        if self.config['WORKFLOW']['MAPPING_KMERS']:
            self.check_file_or_string(level1="PARAMS", level2="MAPPING_KMERS", level3="REF", mandatory=['MAPPING_KMERS'])
        
        # if intersect is true. check reference, gff and feature if mapping of kmers is activated
        # if intersect is true. check reference, gff and feature  if assembly_kmers is activated
        if self.config['WORKFLOW']['INTERSECT'] :
            self.check_file_or_string(level1="PARAMS", level2="INTERSECT", level3="GFF", mandatory=['INTERSECT'])
            self.check_file_or_string(level1="PARAMS", level2="INTERSECT", level3="FEATURE")

        if self.config['WORKFLOW']['ASSEMBLY_KMERS'] and not self.config['WORKFLOW']['LFMM'] and not self.config['WORKFLOW']['PCADAPT']:
            raise ValueError(
               f"CONFIG FILE CHECKING ERROR : ASSEMBLY_KMERS is irrelevant if you have not activated PCADAPT or LFMM !!\n")

        # manhattan plot of the contigs in the report, only possible if they are mapped
        manhattan_contigs = self.config['PARAMS']['ASSEMBLY_KMERS'].get('MANHATTAN_CONTIGS', False)
        self.config['PARAMS']['ASSEMBLY_KMERS']['MANHATTAN_CONTIGS'] = bool(
            manhattan_contigs and self.config['PARAMS']['ASSEMBLY_KMERS']['MAPPING_CONTIGS'])

        if self.config['PARAMS']['ASSEMBLY_KMERS']['MAPPING_CONTIGS'] :
            self.check_file_or_string(level1="PARAMS", level2="ASSEMBLY_KMERS", level3="REF", mandatory=['ASSEMBLY_KMERS'])
        
        if self.config['WORKFLOW']['MAPPING_KMERS']:
            self.check_file_or_string(level1="PARAMS", level2="MAPPING_KMERS", level3="REF", mandatory=['MAPPING_KMERS'])
            # chromosomes drawn in the manhattan plots of the report. an empty list (or a config
            # file written before this parameter existed) means "let iKISS choose", see
            # MAX_CONTIGS_REPORT. names absent from the reference are only warned about in the report
            plot_chromosomes = self.config['PARAMS']['MAPPING_KMERS'].get('PLOT_CHROMOSOMES') or []
            if not isinstance(plot_chromosomes, (list, tuple)):
                raise TypeError(
                    f"CONFIG FILE CHECKING ERROR :  PARAMS/MAPPING_KMERS/PLOT_CHROMOSOMES must be a list of sequence names (or an empty list) !! \n")
            if not all(isinstance(name, str) for name in plot_chromosomes):
                raise TypeError(
                    f"CONFIG FILE CHECKING ERROR :  PARAMS/MAPPING_KMERS/PLOT_CHROMOSOMES must only contain sequence names, quote them if they look like numbers !! \n")
            self.config['PARAMS']['MAPPING_KMERS']['PLOT_CHROMOSOMES'] = [str(name) for name in plot_chromosomes]


        # check if samples file is correct if KMERS_MODULE is activated
        if self.config['WORKFLOW']['KMERS_MODULE']:
            # the share of the samples a kmer is carried by to be counted as soft-core, in the
            # sharing statistics of the report
            soft_core = self.config['PARAMS']['KMERS_MODULE'].get('SOFT_CORE', 0.95)
            if not isinstance(soft_core, (int, float)) or isinstance(soft_core, bool) or not 0 < soft_core <= 1:
                raise TypeError(
                    f"CONFIG FILE CHECKING ERROR : PARAMS/KMERS_MODULE/SOFT_CORE is a share of the samples, between 0 and 1, not {soft_core} !! \n")
            self.config['PARAMS']['KMERS_MODULE']['SOFT_CORE'] = soft_core
            self.check_file_or_string(level1="PARAMS", level2="KMERS_MODULE", level3="SAMPLES_FILE", mandatory=['KMERS_MODULE'])
            # get dico with samples names as key and population as value.
            self.samples = get_dico_samples_and_pop(self, self.get_config_value(level1='PARAMS', level2='KMERS_MODULE', level3='SAMPLES_FILE'))
            # comparing names from reads and names from samples.txt given by user
            if sorted(self.fastq_names_list) != sorted(list(self.samples.keys())):
                print("samples in FASTQ but not in SAMPLES")
                print(set(sorted(self.fastq_names_list)) - set(sorted(list(self.samples.keys()))))
                print("samples in SAMPLES but not in FASTQ")
                print(set(sorted(list(self.samples.keys()))) - set(sorted(self.fastq_names_list)))
                raise ValueError(
                f"CONFIG FILE CHECKING ERROR : FASTQ names and SAMPLES names are different. Please check your samples file !")
            self.samples_summary['samples'] = len(self.samples)
            self.__check_sharing_by_group()



        # check if phenotype file is correct if LFMM is activated
        if self.config['WORKFLOW']['LFMM']:
            self.check_file_or_string(level1="PARAMS", level2='LFMM', level3="PHENOTYPE_FILE", mandatory=['LFMM'])
            self.phenotype = get_dico_phenotype_and_pop(self, self.get_config_value(level1='PARAMS', level2='LFMM',  level3='PHENOTYPE_FILE'))
            variables = self.phenotype_header[1:]
            # SAMPLES_FILE is the authority: the lines outside the run are only counted
            outside = len(set(self.phenotype) - set(self.samples))
            if outside:
                print(f"INFO : {outside} lines of PHENOTYPE_FILE are not samples of the run and are not used")
            self.samples_summary['PHENOTYPE_FILE'] = {'lines': len(self.phenotype), 'not_in_the_run': outside}
            # numbers only, on the lines of the run
            for sample in self.samples:
                for variable, value in zip(variables, self.phenotype.get(sample, [])):
                    if value not in PHENOTYPE_HOLES and not NUMBER.fullmatch(value):
                        hint = ", the decimal mark is the dot" if ',' in value else ""
                        raise ValueError(
                            f"PHENOTYPE_FILE CHECKING FAIL : '{value}' (sample {sample}, column {variable}) is not a number{hint} !")
            # a sample with a hole leaves LFMM, not the run
            left_out = {}
            for sample in self.samples:
                if sample not in self.phenotype:
                    left_out[sample] = "absent from PHENOTYPE_FILE"
                    continue
                holes = [variable for variable, value in zip(variables, self.phenotype[sample]) if value in PHENOTYPE_HOLES]
                if holes:
                    left_out[sample] = (f"no value in {', '.join(holes)}" if len(holes) <= 3
                                        else f"no value in {len(holes)} of {len(variables)} columns")
            self.lfmm_samples = [sample for sample in self.samples if sample not in left_out]
            if left_out:
                print(f"WARNING : {len(left_out)} samples are left out of LFMM, the kmers are counted on "
                      f"{len(self.samples)} samples and LFMM runs on {len(self.lfmm_samples)}: "
                      + "; ".join(f"{sample} ({reason})" for sample, reason in left_out.items()))
            if not self.lfmm_samples:
                empty = [variable for index, variable in enumerate(variables)
                         if all(self.phenotype.get(sample, [''] * len(variables))[index] in PHENOTYPE_HOLES for sample in self.samples)]
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : no sample of SAMPLES_FILE has a complete line in PHENOTYPE_FILE, LFMM has nothing left to analyse"
                    + (f". These columns are empty for every sample, remove them: {empty}" if empty else "") + " !!\n")
            self.samples_summary['LFMM'] = {'samples': len(self.lfmm_samples), 'left_out': left_out}


        # sex detection: the sex is read from a column of the phenotype file
        sex_defaults = {'COLUMN': '', 'MALE': 1, 'FEMALE': 2, 'MIN_FREQ': 0.7, 'MAX_FREQ': 0.3}
        sex_params = self.config['PARAMS'].get('SEX_DETECTION') or {}
        if not self.config['WORKFLOW'].get('SEX_DETECTION', False):
            # the Snakefile reads these values when it is parsed, whether the module is used or not,
            # so a configuration file written before SEX_DETECTION existed keeps working
            self.config['WORKFLOW']['SEX_DETECTION'] = False
            self.config['PARAMS']['SEX_DETECTION'] = {**sex_defaults, **sex_params}
        else:
            missing = [level3 for level3 in sex_defaults if level3 not in sex_params]
            if missing:
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : PARAMS/SEX_DETECTION is missing {missing} !!\n")
            if not self.config['WORKFLOW']['LFMM']:
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : SEX_DETECTION needs LFMM, the sex kmers are selected from the pvalues of the sex column !!\n")
            if not self.config['WORKFLOW']['ASSEMBLY_KMERS']:
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : SEX_DETECTION needs ASSEMBLY_KMERS, the sex kmers are mapped on the contigs of the LFMM outliers !!\n")

            self.sex_column = str(self.config['PARAMS']['SEX_DETECTION']['COLUMN'])
            male = str(self.config['PARAMS']['SEX_DETECTION']['MALE'])
            female = str(self.config['PARAMS']['SEX_DETECTION']['FEMALE'])
            if male == female:
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : PARAMS/SEX_DETECTION/MALE and FEMALE are both '{male}' !!\n")
            for level3 in ("MIN_FREQ", "MAX_FREQ"):
                frequency = self.config['PARAMS']['SEX_DETECTION'][level3]
                if not isinstance(frequency, (int, float)) or isinstance(frequency, bool) or not 0 <= frequency <= 1:
                    raise TypeError(
                        f"CONFIG FILE CHECKING ERROR :  PARAMS/SEX_DETECTION/{level3} must be a frequency between 0 and 1 !! \n")

            # parsed by get_dico_phenotype_and_pop in the LFMM check above
            if self.sex_column not in self.phenotype_header:
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : PARAMS/SEX_DETECTION/COLUMN '{self.sex_column}' is not a column of PHENOTYPE_FILE, found: {self.phenotype_header} !!\n")
            column_index = self.phenotype_header.index(self.sex_column) - 1
            # the samples of the file sex_kmers.py reads: with the PCA, its output, without holes
            pca = self.config['PARAMS']['LFMM']['PHENOTYPE_PCA_ANALYSIS']
            candidates = self.lfmm_samples if pca else list(self.samples)
            sex_of_sample = {sample: self.phenotype[sample][column_index] for sample in candidates if sample in self.phenotype}
            males = [sample for sample in candidates if sex_of_sample.get(sample) == male]
            females = [sample for sample in candidates if sex_of_sample.get(sample) == female]
            left_out = {}
            for sample in self.samples:
                if sample in males or sample in females:
                    continue
                left_out[sample] = "left out of LFMM" if sample not in candidates else "no sex declared"
            undeclared = [sample for sample, reason in left_out.items() if reason == "no sex declared"]
            if undeclared:
                print(f"WARNING : {len(undeclared)} samples have no sex in the column '{self.sex_column}' "
                      f"(MALE is '{male}', FEMALE is '{female}') and are left out of the sex detection only: {undeclared}")
            if not males or not females:
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : the column '{self.sex_column}' of PHENOTYPE_FILE gives "
                    f"{len(males)} males ('{male}') and {len(females)} females ('{female}') among the "
                    f"{len(candidates)} samples the sex detection reads: it compares the two sexes "
                    f"and needs both !!\n")
            self.samples_summary['SEX_DETECTION'] = {'samples': len(males) + len(females), 'males': len(males),
                                                     'females': len(females), 'left_out': left_out}

        # the PCA of the phenotype needs variables to reduce: accession_id is not one, and with
        # SEX_DETECTION the sex column is kept out of it, so a file of accession_id + sex leaves
        # nothing to reduce. Checked here rather than in the notebook, hours of computation later
        if self.config['WORKFLOW']['LFMM'] and self.config['PARAMS']['LFMM']['PHENOTYPE_PCA_ANALYSIS']:
            with open(self.get_config_value(level1='PARAMS', level2='LFMM', level3="PHENOTYPE_FILE"), "r") as phenotype_open:
                header = phenotype_open.readline().strip().split('\t')
            variables = [name for name in header if name not in ('accession_id', self.sex_column)]
            if not variables:
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : PARAMS/LFMM/PHENOTYPE_PCA_ANALYSIS is true but PHENOTYPE_FILE has no variable to reduce, its columns are {header}"
                    + (f" and '{self.sex_column}' is kept out of the PCA by SEX_DETECTION" if self.sex_column else "")
                    + ". Set PHENOTYPE_PCA_ANALYSIS to false, LFMM then uses the phenotype file as it is !!\n")
            if len(variables) == 1:
                print(f"WARNING : PHENOTYPE_FILE has a single variable to reduce ({variables[0]}), "
                      f"the PCA gives one component; PHENOTYPE_PCA_ANALYSIS can be set to false")

        # the plain PCA of one segment: its parameters always have a value, the Snakefile reads
        # them when it is parsed, and a configuration file written before PCA existed keeps working
        pca_defaults = {'K': 4, 'TOP_KMERS': 50}
        pca_params = self.config['PARAMS'].get('PCA') or {}
        self.config['PARAMS']['PCA'] = {**pca_defaults, **pca_params}
        if not self.config['WORKFLOW'].get('PCA', False):
            self.config['WORKFLOW']['PCA'] = False
        else:
            if not self.config['WORKFLOW'].get('KMERS_MODULE', False):
                raise ValueError(
                    "CONFIG FILE CHECKING ERROR : PCA needs KMERS_MODULE, the PCA is computed on a "
                    "segment of the kmers table !!\n")
            for level3 in pca_defaults:
                value = self.config['PARAMS']['PCA'][level3]
                if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                    raise TypeError(
                        f"CONFIG FILE CHECKING ERROR : PARAMS/PCA/{level3} must be a positive "
                        f"integer, not {value} !!\n")

        # diamond blastx of the assembled contigs: the parameters always have a value, the
        # Snakefile reads them when it is parsed
        diamond_defaults = {'DB': '', 'EVALUE': 0.00001, 'MAX_HITS': 5, 'OPTIONS': ''}
        diamond_params = self.config['PARAMS'].get('DIAMOND') or {}
        self.config['PARAMS']['DIAMOND'] = {**diamond_defaults, **diamond_params}
        if not self.config['WORKFLOW'].get('DIAMOND', False):
            self.config['WORKFLOW']['DIAMOND'] = False
        else:
            if not self.config['WORKFLOW'].get('ASSEMBLY_KMERS', False):
                raise ValueError(
                    "CONFIG FILE CHECKING ERROR : DIAMOND needs ASSEMBLY_KMERS, it annotates the "
                    "contigs assembled from the outliers !!\n")
            self.check_file_or_string(level1="PARAMS", level2="DIAMOND", level3="DB",
                                      mandatory=['DIAMOND'])
            database = self.config['PARAMS']['DIAMOND']['DB']
            if not str(database).endswith('.dmnd'):
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : PARAMS/DIAMOND/DB must be a database formatted "
                    f"for diamond (diamond makedb, a .dmnd file), not {database}. A blast "
                    f"database, and nt which is nucleotide, cannot be read by diamond blastx !!\n")
            # the contigs searched are the ones the assembly kept: one threshold, not two, but
            # a short contig translates into too few amino acids for its hits to mean anything
            kept = self.config['PARAMS']['ASSEMBLY_KMERS']['FILTER_CONTIG_SIZE']
            if kept < BLASTX_USEFUL_SIZE:
                print(f"WARNING : DIAMOND searches the contigs of the assembly, kept from "
                      f"{kept} bases (PARAMS/ASSEMBLY_KMERS/FILTER_CONTIG_SIZE). Under "
                      f"{BLASTX_USEFUL_SIZE} bases a contig is fewer than "
                      f"{BLASTX_USEFUL_SIZE // 3} amino acids and diamond will mostly return "
                      f"noise for it: raise FILTER_CONTIG_SIZE if the short contigs are of no "
                      f"use to you, or read the hits of the short ones with caution")

        # genome offset: one climate scenario per line of the manifest
        offset_defaults = {'CLIMATE_FILE': '', 'K': 4, 'PCA_VARIANCE': 95, 'EXCLUDE_VARS': []}
        offset_params = self.config['PARAMS'].get('GENOME_OFFSET') or {}
        if not self.config['WORKFLOW'].get('GENOME_OFFSET', False):
            # same as SEX_DETECTION: the Snakefile reads these values when it is parsed
            self.config['WORKFLOW']['GENOME_OFFSET'] = False
            self.config['PARAMS']['GENOME_OFFSET'] = {**offset_defaults, **offset_params}
        else:
            missing = [level3 for level3 in offset_defaults if level3 not in offset_params]
            if missing:
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : PARAMS/GENOME_OFFSET is missing {missing} !!\n")
            if not self.config['WORKFLOW']['LFMM']:
                raise ValueError(
                    f"CONFIG FILE CHECKING ERROR : GENOME_OFFSET needs LFMM, the offset is computed on the kmers LFMM associated with the phenotype !!\n")
            if type(self.config['PARAMS']['GENOME_OFFSET']['K']) is not int:
                raise TypeError(f"CONFIG FILE CHECKING ERROR :  PARAMS/GENOME_OFFSET/K is not a integer !! \n")
            variance = self.config['PARAMS']['GENOME_OFFSET']['PCA_VARIANCE']
            if not isinstance(variance, (int, float)) or isinstance(variance, bool) or not 0 < variance <= 100:
                raise TypeError(
                    f"CONFIG FILE CHECKING ERROR :  PARAMS/GENOME_OFFSET/PCA_VARIANCE must be a percentage between 0 and 100 !! \n")
            exclude_vars = self.config['PARAMS']['GENOME_OFFSET']['EXCLUDE_VARS'] or []
            if not isinstance(exclude_vars, (list, tuple)) or not all(isinstance(name, str) for name in exclude_vars):
                raise TypeError(
                    f"CONFIG FILE CHECKING ERROR :  PARAMS/GENOME_OFFSET/EXCLUDE_VARS must be a list of variable names (or an empty list) !! \n")
            self.config['PARAMS']['GENOME_OFFSET']['EXCLUDE_VARS'] = list(exclude_vars)

            self.check_file_or_string(level1="PARAMS", level2="GENOME_OFFSET", level3="CLIMATE_FILE", mandatory=['GENOME_OFFSET'])
            self.climate_models = get_climate_models(
                self, self.get_config_value(level1='PARAMS', level2='GENOME_OFFSET', level3="CLIMATE_FILE"))

        if self.config['WORKFLOW']['PCADAPT']:
            if type(self.config['PARAMS']['PCADAPT']['K']) is not int:
                raise TypeError( f"CONFIG FILE CHECKING ERROR :  PARAMS/PCADAPT/K is not a integer !! \n")

            if type(self.config['PARAMS']['PCADAPT']['NB_PLOTS']) is not int:
                raise TypeError( f"CONFIG FILE CHECKING ERROR :  PARAMS/PCADAPT/NB_PLOTS is not a integer !! \n")
            else:
                self.times_pcadapt = self.config['PARAMS']['PCADAPT']['NB_PLOTS']

        if self.config['WORKFLOW']['LFMM']:
            if type(self.config['PARAMS']['LFMM']['K']) is not int:
                raise TypeError( f"CONFIG FILE CHECKING ERROR :  PARAMS/LFMM/K is not a integer !! \n")

            if type(self.config['PARAMS']['LFMM']['NB_PLOTS']) is not int:
                raise TypeError( f"CONFIG FILE CHECKING ERROR :  PARAMS/LFMM/NB_PLOTS is not a integer !! \n")
            else:
                self.times_lfmm = self.config['PARAMS']['LFMM']['NB_PLOTS']

        if self.config['WORKFLOW']['SNMF']:
            if type(self.config['PARAMS']['SNMF']['NB_PLOTS']) is not int:
                raise TypeError( f"CONFIG FILE CHECKING ERROR :  PARAMS/SNMF/NB_PLOTS is not a integer !! \n")
            else:
                self.times_div = self.config['PARAMS']['SNMF']['NB_PLOTS']

        if self.config['WORKFLOW']['SNMF']:
            if type(self.config['PARAMS']['SNMF']['BEST_K']) is not int:
                raise TypeError( f"CONFIG FILE CHECKING ERROR :  PARAMS/SNMF/BEST_K is not a integer !! \n")

            if type(self.config['PARAMS']['SNMF']['K_MIN']) is not int:
                raise TypeError( f"CONFIG FILE CHECKING ERROR :  PARAMS/SNMF/K_MIN is not a integer !! \n")

            if type(self.config['PARAMS']['SNMF']['K_MAX']) is not int:
                raise TypeError( f"CONFIG FILE CHECKING ERROR :  PARAMS/SNMF/K_MAX is not a integer !! \n")

            if type(self.config['PARAMS']['SNMF']['REPETITIONS']) is not int:
                raise TypeError( f"CONFIG FILE CHECKING ERROR :  PARAMS/SNMF/REPETITIONS is not a integer !! \n")

            if self.config['PARAMS']['SNMF']['K_MIN'] >= self.config['PARAMS']['SNMF']['K_MAX'] :
                raise TypeError( f"CONFIG FILE CHECKING ERROR :  K_MIN is greater or equal than K_MAX!! \n")

            if self.config['PARAMS']['SNMF']['BEST_K'] > self.config['PARAMS']['SNMF']['K_MAX'] :
                raise TypeError( f"CONFIG FILE CHECKING ERROR : BEST_K is greater than K_MAX, please adapt SNMF parameters !! \n")

            # snmf only runs K_MIN..K_MAX, so a BEST_K under K_MIN has no run to be drawn from:
            # snmf.R asks LEA for the cross entropy of a K it never computed
            if self.config['PARAMS']['SNMF']['BEST_K'] < self.config['PARAMS']['SNMF']['K_MIN'] :
                raise TypeError( f"CONFIG FILE CHECKING ERROR : BEST_K is lower than K_MIN, please adapt SNMF parameters !! \n")

    def __check_tools_config(self, tool, mandatory=[]):
        """Check if path is a file and if it is not empty
        :return absolute path file"""
        tool_OK = False
        deployment = str(list(self.workflow.deployment_settings.deployment_method)[0])
        # If only envmodule
        if deployment == "env-modules":
            envmodule_key = self.tools_config["ENV-MODULES"][tool]
            if not envmodule_key:
                raise ValueError(
                    f'CONFIG FILE CHECKING FAIL : please check tools_path.yaml in the "ENV-MODULES" section, {tool} is empty')
            tool_OK = True

        if len(mandatory) > 0 and not tool_OK:
            raise FileNotFoundError(
                f'CONFIG FILE CHECKING FAIL : please check tools_path.yaml in the {tool} params, please add module, is mandatory for tool: {" ".join(mandatory)}')

    def __build_tools_activated(self, level1, allow, mandatory=False):
        tools_activate = []
        for tool, activated in self.config[level1].items():
            if tool in allow:
                boolean_activated = var_2_bool(level1, tool, activated)
                if boolean_activated:
                    tools_activate.append(tool)
                    self.set_config_value(level1=level1, level2=tool, value=boolean_activated)
                    #self.__check_tools_config(tool, [tool])
            else:
                raise ValueError(f'CONFIG FILE CHECKING FAIL : {level1} {tool} not allow on iKISS"')
        if len(tools_activate) == 0 and mandatory:
            raise ValueError(f"CONFIG FILE CHECKING FAIL : you need to set True for at least one {level1} from {allow}")
        return tools_activate

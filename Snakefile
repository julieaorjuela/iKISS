#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
from pprint import pprint as pp
from snakemake.logging import logger
from kiss import KIsS

# GLOBAL VARIABLES
# recovery basedir where KIsS is installed
basedir = Path(workflow.snakefile).parent.as_posix()
KISS_PATH = Path(workflow.snakefile).parent

logger.info(f"""
    Welcome to KIsS !
    Created on October 2021
    @author: Julie ORJUELA (DIADE - IRD)
    @email: julie.orjuela@ird.fr
    # a lot of functions are taken from CulebrONT project
    """)

# pp(workflow.basedir)
kiss = KIsS(workflow, config, KISS_PATH)
tools_config = kiss.tools_config
cluster_config = kiss.cluster_config

# print for debug:
logger.debug(pp(kiss))
#exit()


# Getting paths on usefully variables
output_dir = config['DATA']['OUTPUT']
fastq_dir = config['DATA']['FASTQ']
reference_file = config['DATA']['REF']

FASTQ, = glob_wildcards(f"{config['DATA']['FASTQ']}{{fastq}}{kiss.fastq_files_ext}")
SAMPLE, = glob_wildcards(f"{config['DATA']['FASTQ']}{{sample}}_R1{kiss.fastq_files_ext}")

print(FASTQ)
print(SAMPLE)

def get_threads(rule, default):
    """
    give threads or 'cpus-per-task from cluster_config rule : threads to SGE and cpus-per-task to SLURM
    """
    if rule in cluster_config and 'threads' in cluster_config[rule]:
        return int(cluster_config[rule]['threads'])
    elif rule in cluster_config and 'cpus-per-task' in cluster_config[rule]:
        return int(cluster_config[rule]['cpus-per-task'])
    elif '__default__' in cluster_config and 'cpus-per-task' in cluster_config['__default__']:
        return int(cluster_config['__default__']['cpus-per-task'])
    elif '__default__' in cluster_config and 'threads' in cluster_config['__default__']:
        return int(cluster_config['__default__']['threads'])
    return default


rule final:
    input:
        #expand(f"{output_dir}KMERS_GWAS/{{sample}}/{{sample}}_kmers_with_strand", sample=SAMPLE)
        f"{output_dir}KMERS_TABLE/kmers_to_use"


###################### rules
rule kmers_gwas_per_sample:
    """
    run kmers_gwas_per_sample
    """
    threads: get_threads('kmers_gwas_per_sample', 1)
    input:
        forw = f"{fastq_dir}{{sample}}_R1{kiss.fastq_files_ext}"
    params:
        rev = f"{fastq_dir}{{sample}}_R2{kiss.fastq_files_ext}",
        name = f"{{sample}}",
        kmer_size = config['PARAMS']['KMERS_GWAS']['kmer_size'],
        dir = f"{output_dir}KMERS_GWAS/{{sample}}",
    output:
        kmers_file = f"{output_dir}KMERS_GWAS/{{sample}}/{{sample}}_kmers_with_strand",
    log:
        output = f"{output_dir}KMERS_GWAS/{{sample}}/log/{{sample}}_KMERS_GWAS.o",
        error = f"{output_dir}KMERS_GWAS/{{sample}}/log/{{sample}}_KMERS_GWAS.e",
    benchmark:
        f"{output_dir}BENCHMARK/{{sample}}_KMERS_GWAS.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            forward : {input.forw}
        params:
            reverse : {params.rev}
        output:
            kmers_file: {output.kmers_file}
        log:
            output: {log.output}
            error: {log.error}
        """
    singularity:
        tools_config["ENVMODULE"]["KMERS_GWAS"]
    shell:
        """
        cd {params.dir}
        # creating txt files path
        realpath {input.forw} {params.rev} > {params.name}_files.txt
        # calculate canonical and not canonical by each sample
        time kmc_v3 -t{threads} -k{params.kmer_size} -ci2 @{params.name}_files.txt {params.name}_kmc3_canon ./ 1> {log.error} 2> {log.output}
        time kmc_v3 -t{threads} -k{params.kmer_size} -ci0 -b @{params.name}_files.txt {params.name}_kmc3_all ./ 1>> {log.error} 2>> {log.output}
        #combine 2 runs
        time kmers_add_strand_information -c {params.name}_kmc3_canon -n {params.name}_kmc3_all -k {params.kmer_size} -o {params.name}_kmers_with_strand 1>> {log.error} 2>> {log.output}
        """


rule kmers_to_use:
    """
    run create_kmers_table
    """
    threads: get_threads('create_kmers_table', 1)
    input:
        samples_list = expand({rules.kmers_gwas_per_sample.output.kmers_file}, sample=SAMPLE)
    params:
        dir = f"{output_dir}KMERS_TABLE/",
        kmer_size = config['PARAMS']['KMERS_GWAS']['kmer_size'],
        mac = config['PARAMS']['KMERS_GWAS']['mac'],
        p = config['PARAMS']['KMERS_GWAS']['p'],
    output:
        kmers_to_use = f"{output_dir}KMERS_TABLE/kmers_to_use",
    log:
        output = f"{output_dir}KMERS_TABLE/log/KMERS_TO_USE.o",
        error = f"{output_dir}KMERS_TABLE/log/KMERS_TO_USE.e",
    benchmark:
        f"{output_dir}BENCHMARK/KMERS_TO_USE.txt"

    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            forward : {input.samples_list}
        output:
            kmers_to_use: {output.kmers_to_use}
        log:
            output: {log.output}
            error: {log.error}
        """
    singularity:
        tools_config["ENVMODULE"]["KMERS_GWAS"]
    shell:
        """
        cd {params.dir}
        # create file with paths to kmers_with_strand before merging
        realpath {input.samples_list} > tmp.txt;
        awk -F '/' '{{print $_"\t"$NF"TMP" }}' tmp.txt | sed 's/_kmers_with_strandTMP//g' - > kmers_list_paths.txt
        rm tmp.txt
        list_kmers_found_in_multiple_samples -l kmers_list_paths.txt -k {params.kmer_size} --mac {params.mac} -p {params.p} -o {output.kmers_to_use} 1> {log.error} 2> {log.output}
        """


# # create the kmer table
# build_kmers_table -l kmers_list_paths.txt -k 31 -a kmers_to_use -o kmers_table
#
# # phenotype file
#
# realpath */*_kmers_with_strand | awk -F '/' '{print $8 }' - > samples.txt
# VAR=`wc -l samples.txt | cut -d' ' -f1 `
# seq ${VAR} > tmp.txt
# paste samples.txt tmp.txt > phenotype.pheno
#
# # plink binary
# kmers_table_to_bed -t kmers_table -k 31 --maf 0.05 --mac 2 -b 10000000 -o output_file --phentype_file phenotype.pheno
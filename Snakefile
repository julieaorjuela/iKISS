#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
from pathlib import Path
from snakemake.logging import logger
from kiss import KIsS
import glob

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
#logger.debug(pp(kiss))
#exit()


# Getting paths on usefully variables
output_dir = config['DATA']['OUTPUT']
fastq_dir = config['DATA']['FASTQ']
reference_file = config['DATA']['REF']
basename_reference = Path(reference_file).stem

FASTQ, = glob_wildcards(f"{config['DATA']['FASTQ']}{{fastq}}{kiss.fastq_files_ext}")
SAMPLE, = glob_wildcards(f"{config['DATA']['FASTQ']}{{sample}}_R1{kiss.fastq_files_ext}")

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
    if workflow.global_resources["_cores"]:
        return workflow.global_resources["_cores"]
    return default


#PATH': export PATH=/home/orjuela/Documents/tools/kmers_gwas/bin:/home/orjuela/Documents/tools/kmers_gwas/external_programs/:$PATH

rule final:
    input:
        f"{output_dir}9.KMERPOSITION/kmer_position_merged.txt",
        f"{output_dir}7.MERGED_PCADAPT/merged_pcadapt.csv",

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
        dir = f"{output_dir}1.KMERS_GWAS/{{sample}}",
    output:
        kmers_file = f"{output_dir}1.KMERS_GWAS/{{sample}}/{{sample}}_kmers_with_strand",
    log:
        output = f"{output_dir}1.KMERS_GWAS/{{sample}}/log/{{sample}}_KMERS_GWAS.o",
        error = f"{output_dir}1.KMERS_GWAS/{{sample}}/log/{{sample}}_KMERS_GWAS.e",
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
        kmc_v3 -t{threads} -k{params.kmer_size} -ci2 @{params.name}_files.txt {params.name}_kmc3_canon ./ 1> {log.error} 2> {log.output}
        kmc_v3 -t{threads} -k{params.kmer_size} -ci0 -b @{params.name}_files.txt {params.name}_kmc3_all ./ 1>> {log.error} 2>> {log.output}
        #combine 2 runs
        kmers_add_strand_information -c {params.name}_kmc3_canon -n {params.name}_kmc3_all -k {params.kmer_size} -o {params.name}_kmers_with_strand 1>> {log.error} 2>> {log.output}
        """


rule kmers_to_use:
    """
    run kmers_to_use
    """
    threads: get_threads('kmers_to_use', 1)
    input:
        samples_list = expand({rules.kmers_gwas_per_sample.output.kmers_file}, sample=SAMPLE)
    params:
        dir = f"{output_dir}2.KMERS_TABLE/",
        kmer_size = config['PARAMS']['KMERS_GWAS']['kmer_size'],
        mac = config['PARAMS']['KMERS_GWAS']['mac'],
        p = config['PARAMS']['KMERS_GWAS']['p'],
        kmers_list_path = f"{output_dir}2.KMERS_TABLE/kmers_list_paths.txt",
    output:
        pheno = f"{output_dir}2.KMERS_TABLE/phenotype.pheno",
        kmers_to_use = f"{output_dir}2.KMERS_TABLE/kmers_to_use",
    log:
        output = f"{output_dir}2.KMERS_TABLE/log/KMERS_TO_USE.o",
        error = f"{output_dir}2.KMERS_TABLE/log/KMERS_TO_USE.e",
    benchmark:
        f"{output_dir}BENCHMARK/KMERS_TO_USE.txt"

    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            samples_list : {input.samples_list}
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
        realpath {input.samples_list} > samples.txt;
        awk -F '/' '{{print $_"\t"$NF"TMP" }}' samples.txt | sed 's/_kmers_with_strandTMP//g' - > {params.kmers_list_path}
        cut -f2 {params.kmers_list_path} > samples.txt
        # creating phenotype file to use after on table2bed rule
        VAR=`wc -l samples.txt | cut -d' ' -f1 `
        seq ${{VAR}} > tmp.txt
        paste samples.txt tmp.txt > {output.pheno}
        rm samples.txt tmp.txt
        
        # calculate kmers to use
        list_kmers_found_in_multiple_samples -l {params.kmers_list_path} -k {params.kmer_size} --mac {params.mac} -p {params.p} -o {output.kmers_to_use} 1> {log.error} 2> {log.output}
        """

rule kmers_table:
    """
    run create_kmers_table
    """
    threads: get_threads('create_kmers_table', 1)
    input:
        kmers_to_use = rules.kmers_to_use.output.kmers_to_use
    params:
        dir = f"{output_dir}2.KMERS_TABLE/",
        kmer_size = config['PARAMS']['KMERS_GWAS']['kmer_size'],
        kmers_list_path = f"{output_dir}2.KMERS_TABLE/kmers_list_paths.txt",
        kmers_table_name = f"kmers_table",
    output:
        kmers_table = f"{output_dir}2.KMERS_TABLE/kmers_table.table",
    log:
        output = f"{output_dir}2.KMERS_TABLE/log/KMERS_TABLE.o",
        error = f"{output_dir}2.KMERS_TABLE/log/KMERS_TABLE.e",
    benchmark:
        f"{output_dir}BENCHMARK/KMERS_TABLE.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            kmers_to_use : {input.kmers_to_use}
        output:
            kmers_table: {output.kmers_table}
        log:
            output: {log.output}
            error: {log.error}
        """
    singularity:
        tools_config["ENVMODULE"]["KMERS_GWAS"]
    shell:
        """
        cd {params.dir}
        # create the kmer table
        build_kmers_table -l {params.kmers_list_path} -k {params.kmer_size} -a {input.kmers_to_use} -o {params.kmers_table_name} 1> {log.error} 2> {log.output}
        """

##### BED WC
checkpoint kmers_table_to_bed:
    """
    run kmers_table_to_bed
    """
    threads: get_threads('kmers_table_to_bed', 1)
    input:
        kmers_table = rules.kmers_table.output.kmers_table,
    params:
        dir = f"{output_dir}3.TABLE2BED/",
        kmers_table_name = f"{output_dir}2.KMERS_TABLE/kmers_table",
        pheno = rules.kmers_to_use.output.pheno,
        kmer_size = config['PARAMS']['KMERS_GWAS']['kmer_size'],
        mac = config['PARAMS']['KMERS_GWAS']['mac'],
        maf = config['PARAMS']['KMERS_GWAS']['maf'],
        nb_kmers_in_bed = config['PARAMS']['KMERS_GWAS']['b'],
        bed_name = f"output_file",
    output:
        bed = directory(f"{output_dir}3.TABLE2BED/"),
    log:
        output = f"{output_dir}3.TABLE2BED/log/TABLE2BED.o",
        error = f"{output_dir}3.TABLE2BED/log/TABLE2BED.e",
    benchmark:
        f"{output_dir}BENCHMARK/TABLE2BED.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            kmers_table : {input.kmers_table}
        output:
            kmers_table: {output.bed}
        log:
            output: {log.output}
            error: {log.error}
        """
    singularity:
        tools_config["ENVMODULE"]["KMERS_GWAS"]
    shell:
        """
        cd {params.dir}
        # obtain the plink binary files (bed, fam, bim) 
        kmers_table_to_bed -t {params.kmers_table_name} -k {params.kmer_size} --maf {params.maf} --mac {params.mac} -b {params.nb_kmers_in_bed} -o {params.bed_name} --phentype_file {params.pheno} 1>> {log.error} 2>> {log.output}
        """

rule extract_kmers_from_bed:
    """
    extract_kmers_from_bed
    """
    threads: get_threads('extract_kmers_from_bed', 1)
    input:
        bed = f"{output_dir}3.TABLE2BED/{{bed}}.bed"
    params:
        dir = f"{output_dir}4.EXTRACT_FASTQ/",
        tmp = f"{output_dir}3.TABLE2BED/{{bed}}.fastq",
    output:
        fastq = f"{output_dir}4.EXTRACT_FASTQ/{{bed}}.fastq",
    log:
        output = f"{output_dir}4.EXTRACT_FASTQ/log/{{bed}}_EXTRACT_FASTQ.o",
        error = f"{output_dir}4.EXTRACT_FASTQ/log/{{bed}}_EXTRACT_FASTQ.e",
    benchmark:
        f"{output_dir}BENCHMARK/{{bed}}_EXTRACT_FASTQ.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            bed : {input.bed}
        output:
            fastq: {output.fastq}
        log:
            output: {log.output}
            error: {log.error} 
        """
    shell:
        """
        (cd {params.dir}
        python3 {KISS_PATH}/kmer-bed2fastq.py -b {input.bed} 
        mv {params.tmp} {output.fastq}) 1> {log.error} 2> {log.output}
        """

rule index_ref:
    """
    index_ref
    """
    threads: get_threads('index_ref', 4)
    input:
        ref = reference_file
    params:
        ref_dir = f"{output_dir}8.MAPPING/REF",
        index_options = config['PARAMS']['MAPPING']['index_options'],
    output:
        new_ref = f"{output_dir}8.MAPPING/REF/{basename_reference}.fasta",
        index_ref = f"{output_dir}8.MAPPING/REF/{basename_reference}.fasta.pac",
    log:
        output = f"{output_dir}8.MAPPING/log/{basename_reference}_INDEXING.o",
        error = f"{output_dir}8.MAPPING/log/{basename_reference}_INDEXING.e",
    benchmark:
        f"{output_dir}BENCHMARK/{basename_reference}_INDEXING.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            ref: {input.ref}
        output:
            index : {output.index_ref}
        log:
            output: {log.output}
            error: {log.error} 
        """
    shell:
        """
        (mkdir -p {params.ref_dir}
        cd {params.ref_dir}
        cp {reference_file} {output.new_ref} 
        bwa index {params.index_options} {output.new_ref} ) 1> {log.error} 2> {log.output}
        """


rule mapping_kmers:
    """
    mapping_kmers
    """
    threads: get_threads('mapping_kmers', 4)
    input:
        fastq = f"{output_dir}4.EXTRACT_FASTQ/{{bed}}.fastq",
        ref = rules.index_ref.output.new_ref
    params:
        dir = f"{output_dir}8.MAPPING/",
        sai = f"{output_dir}8.MAPPING/{{bed}}_vs_{basename_reference}.sai",
        bam = f"{output_dir}8.MAPPING/{{bed}}_vs_{basename_reference}.bam",
    output:
        sortedbam = f"{output_dir}8.MAPPING/{{bed}}_vs_{basename_reference}_sorted.bam",
    log:
        output = f"{output_dir}8.MAPPING/log/{{bed}}_vs_{basename_reference}_MAPPING.o",
        error = f"{output_dir}8.MAPPING/log/{{bed}}_vs_{basename_reference}_MAPPING.e",
    benchmark:
        f"{output_dir}BENCHMARK/{{bed}}_vs_{basename_reference}_MAPPING.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            fastq: {input.fastq}
        output:
            bam : {output.sortedbam}
        log:
            output: {log.output}
            error: {log.error} 
        """
    shell:
        """
        (cd {params.dir}
        bwa aln -t {threads} {input.ref} {input.fastq} > {params.sai}
        bwa samse -f {params.bam} {input.ref} {params.sai} {input.fastq} 
        samtools sort {params.bam} -o {output.sortedbam}       
        samtools index {output.sortedbam}
        samtools idxstats {output.sortedbam} > {output.sortedbam}.idxstats 
        samtools stats {output.sortedbam} > {output.sortedbam}.stats) 1> {log.error} 2> {log.output}
        """


rule filter_bam:
    """
    filter_bam
    """
    threads: get_threads('filter_bam', 4)
    input:
        sortedbam = f"{output_dir}8.MAPPING/{{bed}}_vs_{basename_reference}_sorted.bam",
    params:
        dir = f"{output_dir}8.MAPPING/",
        unmapped = temp(f"{output_dir}8.MAPPING/{{bed}}_vs_{basename_reference}_F4.bam"),
    output:
        filterbam = f"{output_dir}8.MAPPING/{{bed}}_vs_{basename_reference}_F4MQ10.bam",
    log:
        output = f"{output_dir}8.MAPPING/log/{{bed}}_vs_{basename_reference}_F4MQ10.o",
        error = f"{output_dir}8.MAPPING/log/{{bed}}_vs_{basename_reference}_F4MQ10.e",
    benchmark:
        f"{output_dir}BENCHMARK/{{bed}}_vs_{basename_reference}_F4MQ10.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            sortedbam: {input.sortedbam}
        output:
            filterbam : {output.filterbam}
        log:
            output: {log.output}
            error: {log.error} 
        """
    shell:
        """
        (cd {params.dir}
        samtools view -bh -F 4 {input.sortedbam} > {params.unmapped}
        samtools view -bh -q 10 {params.unmapped} > {output.filterbam}) 1> {log.error} 2> {log.output}
        """
# TODO : sortir les paramettres de filtrage dans le config

rule kmer_position_from_bam:
    """
    kmer_position_from_bam
    """
    threads: get_threads('kmer_position_from_bam', 4)
    input:
        filterbam = f"{output_dir}8.MAPPING/{{bed}}_vs_{basename_reference}_F4MQ10.bam",
    params:
        dir = f"{output_dir}8.MAPPING/",
        name=f"{{bed}}",
        tmpposition = temp(f"{output_dir}9.KMERPOSITION/{{bed}}_vs_{basename_reference}_TMPKMERPOSITION.txt"),
    output:
        position = f"{output_dir}9.KMERPOSITION/{{bed}}_vs_{basename_reference}_KMERPOSITION.txt",
    log:
        output = f"{output_dir}9.KMERPOSITION/log/{{bed}}_vs_{basename_reference}_KMERPOSITION.o",
        error = f"{output_dir}9.KMERPOSITION/log/{{bed}}_vs_{basename_reference}_KMERPOSITION.e",
    benchmark:
        f"{output_dir}BENCHMARK/{{bed}}_vs_{basename_reference}_F4MQ10.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            filterbam: {input.filterbam}
        output:
            position : {output.position}
        log:
            output: {log.output}
            error: {log.error} 
        """
    shell:
        """
        (cd {params.dir}
        echo {params.name}
        name={params.name}
        samtools view {input.filterbam} | cut -f1-4,10 - > {params.tmpposition}
        awk '{{if ($2=="16") print "{params.name}\t"$1"\t"$5"\t"$3"\t"$4+16; else print "{params.name}\t"$1"\t"$5"\t"$3"\t"$4}}' {params.tmpposition} > {output.position}) 1> {log.error} 2> {log.output}
        #rm {params.tmpposition}
        """

###################################### BED WC

def aggregate_bam(wildcards):
    checkpoint_output = checkpoints.kmers_table_to_bed.get(**wildcards).output[0]
    bed=glob_wildcards(os.path.join(checkpoint_output,"{bed}.bed")).bed
    return expand(f"{output_dir}9.KMERPOSITION/{{bed}}_vs_{basename_reference}_KMERPOSITION.txt", bed=bed)

# merge bed wc
rule merge_kmer_position:
    """
    list plink files
    """
    threads: get_threads('list_plink', 1)
    input:
        list = aggregate_bam,
    params:
        dir = f"{output_dir}9.KMERPOSITION/"
    output:
        combined = f"{output_dir}9.KMERPOSITION/kmer_position_merged.txt",
    log:
        output = f"{output_dir}9.KMERPOSITION/log/KMERPOSITION_MERGING.o",
        error = f"{output_dir}9.KMERPOSITION/log/KMERPOSITION_MERGING.e",
    benchmark:
        f"{output_dir}BENCHMARK/KMERPOSITION_MERGING.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            list : {input.list}
        output:
            combined: {output.combined}
        log:
            output: {log.output}
            error: {log.error}
        """
    singularity:
        tools_config["ENVMODULE"]["KMERS_GWAS"]
    shell:
        """
        (cd {params.dir} 
        cat *KMERPOSITION.txt > tmp.txt
        mv tmp.txt {output.combined} ) 1> {log.error} 2> {log.output}
        """

###################################################################################"
###################################################################################"

##### SEGMENT WC
checkpoint split_bed:
    """
    from a bed, random kmers in several list before to PCA
    """
    threads: get_threads('split_bed', 1)
    input:
        bed = f"{output_dir}3.TABLE2BED/{{bed}}.bed",
        fastq = f"{output_dir}4.EXTRACT_FASTQ/{{bed}}.fastq",
        #fastq = rules.extract_kmers_from_bed.output.fastq,
    params:
        nb_kmers_in_bed = config['PARAMS']['KMERS_GWAS']['SPLIT_LIST_SIZE'],
        name = f"{{bed}}",
        min_lenght =  config['PARAMS']['KMERS_GWAS']['MIN_LIST_SIZE'],
    output:
        dir = directory(f"{output_dir}5.RANGES/{{bed}}")
    log:
        output = f"{output_dir}5.RANGES/log/{{bed}}_RANGES.o",
        error = f"{output_dir}5.RANGES/log/{{bed}}_RANGES.e",
    benchmark:
        f"{output_dir}BENCHMARK/{{bed}}_RANGES.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            bed : {input.bed}
            fastq: {input.fastq}
        params:
            name : {params.name} 
        output:
            dir : {output.dir}
        log:
            output: {log.output}
            error: {log.error}
        """
    shell:
        """
        echo {input.bed}
        VAR=`wc -l {input.fastq} | cut -d' ' -f1 `;
        FILE_LENGHT=$((${{VAR}}/4));
        python3 {KISS_PATH}/split_bed.py --list_length {params.nb_kmers_in_bed} --file_length $FILE_LENGHT --min_length {params.min_lenght} --output-name {params.name} --output-dir {output.dir} 1> {log.error} 2> {log.output}
        """

rule pcadapt:
    """
    pca using a segment
    """
    threads: get_threads('pcadapt', 1)
    input:
        kmer_list_file = f"{output_dir}5.RANGES/{{bed}}/{{segment}}.txt"
    params:
        bed = f"{output_dir}3.TABLE2BED/{{bed}}.bed",
        bim = f"{output_dir}3.TABLE2BED/{{bed}}.bim",
        fam = f"{output_dir}3.TABLE2BED/{{bed}}.fam",
    output:
        outliers = f"{output_dir}6.PCADAPT/{{bed}}_{{segment}}_outlier.BH0.05.pcadapt.csv",
        pvalues = f"{output_dir}6.PCADAPT/{{bed}}_{{segment}}_outlier.BH0.05.pcadapt.pvalues",
    log:
        output = f"{output_dir}6.PCADAPT/log/{{bed}}_{{segment}}_PCADAPT.o",
        error = f"{output_dir}6.PCADAPT/log/{{bed}}_{{segment}}_PCADAPT.e",
    benchmark:
        f"{output_dir}BENCHMARK/{{bed}}_{{segment}}_PCADAPT.txt"
    message:
        """
        Launching {rule}
        threads: {threads}
        input:
            kmer_list_file : {input.kmer_list_file}
        params:
            bed : {params.bed}
        output:
            outliers: {output.outliers}
        log:
            output: {log.output}
            error: {log.error}
        """
    shell:
        """
        (NSAMPLES=`wc -l {params.fam} | cut -d' ' -f1 `
        Rscript {KISS_PATH}/pcadapt.R -e {params.bed} -i {params.bim} -a {params.fam} -o {output.outliers} -k {input.kmer_list_file} -n $NSAMPLES) 1>{log.output} 2>{log.error}
        """

# nested wc https://stackoverflow.com/questions/58823881/how-are-nested-checkpoints-resolved-in-snakemake/58859794#58859794
def aggregate_segments_to_pca(wildcards):
    outputs_bed = glob.glob(f"{checkpoints.kmers_table_to_bed.get().output}/*.bed")
    outputs_bed = [output.split('/')[-1].split('.bed')[0] for output in outputs_bed]
    split_files = []
    for bed in outputs_bed:
        outputs_segment = glob.glob(f"{checkpoints.split_bed.get(bed=bed).output}/*.txt")
        outputs_segment = [output.split('/')[-1].split('.txt')[0] for output in outputs_segment]
        for segment in outputs_segment:
            #split_files.append(f'{output_dir}5.RANGES/{bed}/{segment}.txt')
            split_files.append(f'{output_dir}6.PCADAPT/{bed}_{segment}_outlier.BH0.05.pcadapt.pvalues')
    return split_files


rule merge_pcadapt:
    """
    merging under selection kmers detected by pcadapt
    """
    threads: get_threads('merge_pcadapt', 1)
    input:
        pcas = aggregate_segments_to_pca,
    params:
        dir = f"{output_dir}6.PCADAPT/"
    output:
        combined = f"{output_dir}7.MERGED_PCADAPT/merged_pcadapt.csv",
    log:
        output = f"{output_dir}7.MERGED_PCADAPT/log/MERGED_PCADAPT.o",
        error = f"{output_dir}7.MERGED_PCADAPT/log/MERGED_PCADAPT.e",
    benchmark:
        f"{output_dir}BENCHMARK/MERGED_PCADAPT.txt",
    message:
        """
        Launching {rule}
        threads: {threads}
        output:
            combined: {output.combined}
        log:
            output: {log.output}
            error: {log.error}
        """
    shell:
        """
        (cd {params.dir}
        cat *pvalues > tmp.csv
        mv tmp.csv {output.combined} ) 1>{log.output} 2>{log.error}
        """

# TODO : pcadapt.R samples names into PCA : ?fichier input with samples name?
# TODO : pcadapt.R export pvalues of the whole of kmers in a file : ?fichier input with samples name? OK
# TODO : pcadapt.R recuperer la seq du kmer sous selection OK
# TODO : pcadapt.R ajouter le nom du fichier initial au nom du kmer OK


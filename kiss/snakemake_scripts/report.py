#!/usr/bin/env python3

import nbformat as nbf
from pathlib import Path, PurePosixPath
from datetime import datetime

nb = nbf.v4.new_notebook()
nb['cells'] = []

date_time = datetime.now()

jupyter = snakemake.output[0]
jupyter = f"{Path(jupyter).resolve()}"
name_jupyter = PurePosixPath(jupyter).stem
dir_jupyter = PurePosixPath(jupyter).parent
csv = f"{dir_jupyter}/{name_jupyter}.csv"

kmer_module_file_list = list(snakemake.params.list_log_kmer_per_sample)
#print (kmer_module_file_list)

rep_table2bed = snakemake.params.kmer_table_rep
#print(rep_table2bed)


############################# KMERS BY SAMPLE ########################

texte = f"""\
# KIsS REPORT 💋

Date:  {date_time}

Licensed under CeCill-C and GPLv3.

By Julie Orjuela (UMR DIADE - IRD) 

This is an auto-generated jupyter notebook from KIsS package 🐍.

------------------------------------
### KMERS IN READS

 """
code = f"""\
from pathlib import Path, PurePosixPath
import pandas as pd
pd.set_option("display.precision", 2)

file_list = {kmer_module_file_list}
output_file = "{csv}"

data = {{}}
for file in file_list:
    file = Path(file).resolve()
    name = PurePosixPath(file).stem.split('_KMERS_MODULE')[0]
    dir = PurePosixPath(file).parent
    with open (file, 'r') as f:
        liste = []
        for line in f:
            if "Total no. of reads" in line : 
                reads = int(line.strip().split(":")[1])
                liste.append(reads)
            if "Canonized kmers:" in line : 
                canonized = int(line.strip().split("\\t")[1])
                liste.append(canonized)
            if "Non-canon kmers:" in line : 
                non_canonized = int(line.strip().split("\\t")[1])
                liste.append(non_canonized)
            if "Non-canon kmers found:" in line : 
                non_canonized_founded = int(line.strip().split("\\t")[1])
                liste.append(non_canonized_founded)
            if "kmers to save:" in line : 
                tosave = int(line.strip().split(":")[1])
                liste.append(tosave)               
    data[name] = liste    
df_kmer_module = pd.DataFrame.from_dict(data, orient='index', columns=['reads_R1', 'reads_R2', 'Canonized', 'Non-canonized', 'Non-canonized_found','kmers_saved'])
df_kmer_module.to_csv(output_file)
df_kmer_module
"""

nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))


############################# TABLE ########################
texte = f"""\
------------------------------------
### KMER2TABLE STEP

KIsS uses [kmersGWAS](https://github.com/voichek/kmersGWAS) tool to generate a binary table of kmers.  This absence/presence table is splitted in several ones. Here you can see how many kmers are in each bim file.
"""
code = f"""\
from pathlib import Path, PurePosixPath
import pandas as pd
import subprocess

bims = []
nb_lines = []

source = Path("{rep_table2bed}")
for x in source.iterdir():
    if x.name.endswith('.bim'):
        file = f"{rep_table2bed}/{{x.name}}"
        command = ["wc", "-l", file]
        process = subprocess.Popen(command, stdout=subprocess.PIPE)
        data = process.communicate()
        lines = int(str(data[0]).strip().split(' ')[0].removeprefix('b').removeprefix("\'"))
        bims.append(x.name)
        nb_lines.append(lines)
        df = pd.DataFrame(list(zip(bims, nb_lines)), columns =['bim_name', 'nb_lines'])
df
"""

nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))


pvalues_pcadapt = snakemake.params.pvalues_pcadapt
outliers_pcadapt = snakemake.params.outliers_pcadapt
plots_pcadapt =  snakemake.params.plots_pcadapt
outliers_lfmm = snakemake.params.outliers_lfmm
plots_lfmm =  snakemake.params.plots_lfmm
outliers_pcadapt_with_position = snakemake.params.outliers_pcadapt_with_position
outliers_lfmm_with_position = snakemake.params.outliers_lfmm_with_position


############################# PCA ########################

texte_pcadapt = f"""\
------------------------------------
### PCADAPT ANALYSIS

KIsS uses [pcadapt](https://cran.r-project.org/web/packages/pcadapt/index.html) tool to detect significant kmers under selection.

Number of kmers under selection detected by pcadapt are summary here.

"""
code_pcadapt = f"""\
from pathlib import Path, PurePosixPath
import pandas as pd
import subprocess

file = []
nb_lines = []
source = Path("{outliers_pcadapt}")
print (source)
file_name = source.stem
print (file_name)
command = ["wc", "-l", source]
process = subprocess.Popen(command, stdout=subprocess.PIPE)
data = process.communicate()
lines = int(str(data[0]).strip().split(' ')[0].removeprefix('b').removeprefix("\'"))
file.append(file_name)
nb_lines.append(lines)
df = pd.DataFrame(list(zip(file, nb_lines)), columns =['file', 'nb_lines'])
df
"""

texte_pcadapt_bis = f"""\
### pcadapt plots 

Explore the [6.PCADAPT]({plots_pcadapt}) directory and check Projection onto PC1 and PC2, Manhattan Plot, Q-Q plot and also statistical distribution of pvalues.
"""

if "PCADAPT" in snakemake.params.workflow_steps:
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt))
    nb['cells'].append(nbf.v4.new_code_cell(code_pcadapt))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_bis))


############################# LFMM ########################

texte_lfmm = f"""\
------------------------------------
### LFMM ANALYSIS

KIsS uses [lfmm](https://cran.r-project.org/web/packages/pcadapt/index.html) tool to detect significant kmers associated with a phenotype.

Number of kmers under selection detected by lfmm are summary here.

"""
code_lfmm = f"""\
from pathlib import Path, PurePosixPath
import pandas as pd
import subprocess

file = []
nb_lines = []
source = Path("{outliers_lfmm}")
print (source)
file_name = source.stem
print (file_name)
command = ["wc", "-l", source]
process = subprocess.Popen(command, stdout=subprocess.PIPE)
data = process.communicate()
lines = int(str(data[0]).strip().split(' ')[0].removeprefix('b').removeprefix("\'"))
file.append(file_name)
nb_lines.append(lines)
df = pd.DataFrame(list(zip(file, nb_lines)), columns =['file', 'nb_lines'])
df
"""


texte_lfmm_bis = f"""\
### lfmm plots 

Explore the [6.LFMM]({plots_lfmm}) directory and check Manhattan Plot and Q-Q plot.

"""



if "LFMM" in snakemake.params.workflow_steps:
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm))
    nb['cells'].append(nbf.v4.new_code_cell(code_lfmm))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_bis))


txt_config = Path(snakemake.params.txt_config)


############################# CONFIG ########################
#texte_yaml = f"""\
#------------------------------------
### Configuration file

#Here you can find workflow and parameters used by KIsS
#"""
#code_yaml = f"""\
#import yaml
#file = "{txt_config}"
#experiment_details = yaml.safe_load(open(file))
#experiment_details
#"""

#nb['cells'].append(nbf.v4.new_markdown_cell(texte_yaml))
#nb['cells'].append(nbf.v4.new_code_cell(code_yaml))

with open(jupyter, 'w') as f:
    nbf.write(nb, f)
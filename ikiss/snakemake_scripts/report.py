#!/usr/bin/env python3

import nbformat as nbf
import shutil
from pathlib import Path, PurePosixPath
from datetime import datetime

nb = nbf.v4.new_notebook()

date_time = datetime.now()
# methods
outliers_pcadapt_position = ""
outliers_lfmm_position = ""
# mapping and outliers
stats_pcadapt = ""
stats_lfmm = ""
# intersect after kmers mapping
stats_outliers_pcadapt = ""
stats_outliers_lfmm = ""
# kmers assembly 
contigs_pcadapt_csv = ""
contigs_lfmm_csv = ""
# intersect from contigs 
stats_contigs_pcadapt = ""
stats_contigs_lfmm = ""
# matrix global
kmers_matrix_intersect_stats = ""
kmers_matrix_mapping_stats = ""
kmers_table = ""

# to _quarto.yml
options=[]


jupyter = snakemake.output[0]
jupyter = f"{Path(jupyter).resolve()}"
name_jupyter = PurePosixPath(jupyter).stem
dir_jupyter = PurePosixPath(jupyter).parent
csv = f"{dir_jupyter}/{name_jupyter}.csv"

# cp _quarto.yml to QMD rep before to changes inside
quarto_yml = snakemake.params["yml"]
book_dir_qmd = snakemake.params["book_dir_qmd"]
new_quarto_yml = f"{book_dir_qmd}_quarto.yml"

#print(snakemake.params['workflow_steps'])
#print(snakemake.input.keys())
#print(snakemake.params.keys())
##### variables from input

#if config['WORKFLOW']['SNMF']
if "method_diversity" in snakemake.input.keys():
    for ele in list(snakemake.input["method_diversity"]):
        if 'SNMF' in ele:
            out_snmf = ele

## if config['WORKFLOW']['PCADAPT'] or config['WORKFLOW']['LFMM']
if "method_kmers" in snakemake.input.keys():
    for ele in list(snakemake.input["method_kmers"]): 
        if 'PCADAPT' in ele:
            outliers_pcadapt = ele
        elif 'LFMM' in ele:
            outliers_lfmm = ele

##  if config['WORKFLOW']['MAPPING_KMERS']:
if "outliers_and_mapping" in snakemake.input.keys():
    for ele in list(snakemake.input["outliers_and_mapping"]):
        if 'PCADAPT' in ele:
            outliers_pcadapt_position = ele
        elif 'LFMM' in ele:
            outliers_lfmm_position = ele

if "stats" in snakemake.input.keys():
    for ele in list(snakemake.input["stats"]):
        if 'PCADAPT' in ele:
            stats_pcadapt = ele
        elif 'LFMM' in ele:
            stats_lfmm = ele

# if config['WORKFLOW']['ASSEMBLY_KMERS']:
if "outliers_csv" in snakemake.input.keys():
    for ele in list(snakemake.input["outliers_csv"]): 
        if 'PCADAPT' in ele:
            contigs_pcadapt_csv = ele
        elif 'LFMM' in ele:
            contigs_lfmm_csv = ele

# if config['WORKFLOW']['INTERSECT']
if "stats_outliers" in snakemake.input.keys():
    for ele in list(snakemake.input["stats_outliers"]): 
        if 'PCADAPT' in ele:
            stats_outliers_pcadapt = ele
        elif 'LFMM' in ele:
            stats_outliers_lfmm = ele

if "stats_contigs" in snakemake.input.keys():
    for ele in list(snakemake.input["stats_contigs"]): 
        if 'PCADAPT' in ele:
            stats_contigs_pcadapt = ele
        elif 'LFMM' in ele:
            stats_contigs_lfmm = ele

def embed_plots(plots_dir, pattern="*.png"):
    """Copy the plots of a rule next to the qmd files and return the markdown embedding them.

    Copying keeps everything quarto renders inside REPORT/QMD (it does not follow resources
    outside the project directory) and makes the report self-contained."""
    plots_dir = Path(plots_dir)
    images = sorted(plots_dir.glob(pattern)) if plots_dir.is_dir() else []
    if not images:
        return "No plot was generated for this step (see NB_PLOTS in the config file).\n"
    destination = Path(snakemake.params.book_dir_qmd) / "plots" / plots_dir.name
    destination.mkdir(parents=True, exist_ok=True)
    markdown = ""
    for image in images:
        shutil.copy(image, destination / image.name)
        markdown += f"![{image.stem}](plots/{plots_dir.name}/{image.name}){{.center width=90%}}\n\n"
    return markdown


def fill_template(template, parameters, destination):
    """Write a user template (manhattan, snmf) next to the qmd files, with the paths of the run
    in place of the IKISS_PARAMETERS line, and return its name for the links of the report."""
    with open(template) as handle:
        txt = handle.read()
    destination = Path(snakemake.params.book_dir_qmd) / destination
    with open(destination, "w") as out:
        out.write(txt.replace("IKISS_PARAMETERS", parameters))
    return destination.name


def files_by_method(paths):
    """{method: file} from the files expanded over the methods by the Snakefile"""
    return {method: str(path) for method in ("PCADAPT", "LFMM") for path in paths if method in str(path)}


# variables from params
kmer_module_file_list = list(snakemake.params.list_log_kmer_per_sample)
rep_table2bed = snakemake.params.kmer_table_rep
plots_pcadapt = Path(snakemake.params.plots_pcadapt)
plots_lfmm = Path(snakemake.params.plots_lfmm)
plots_snmf = Path(snakemake.params.plots_snmf)
phenotype_pca_html = Path(snakemake.params.phenotype_pca_html)
contig_size = snakemake.params.contig_size
fastq_stats = snakemake.params.fastq_stats
kmers_matrix_intersect_stats = Path(snakemake.params.kmers_matrix_intersect_stats)
kmers_matrix_mapping_stats = Path(snakemake.params.kmers_matrix_mapping_stats)
kmers_table=Path(snakemake.input.kmers_table)


#########################################################################
##                             READS INFO                              ##
#########################################################################
texte = f"""\

# Reads Info
"""

code = f"""\
import pandas as pd

file = "{fastq_stats}"
data = pd.read_csv(file, delimiter="\\t")
data.style.format(thousands=" ", precision=2)
"""

nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))


reads_ipynb = f"{dir_jupyter}/reads.ipynb"
with open(reads_ipynb, 'w') as f:
    nbf.write(nb, f)
nb = nbf.v4.new_notebook()

#########################################################################
##                             KMERS INFO                              ##
#########################################################################
texte = f"""\

# Kmers Info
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
            #if "Total no. of reads" in line : 
            #    reads = int(line.strip().split(":")[1])
            #    liste.append(reads)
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
df_kmer_module = pd.DataFrame.from_dict(data, orient='index', columns=['Canonized', 'Non-canonized', 'Non-canonized_found','kmers_saved'])
df_kmer_module.to_csv(output_file)
df_kmer_module.style.format(thousands=" ", precision=2)

"""

nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

kmers_info_ipynb = f"{dir_jupyter}/kmers_info.ipynb"
with open(kmers_info_ipynb, 'w') as f:
    nbf.write(nb, f)
nb = nbf.v4.new_notebook()

#########################################################################
##                             KMERS MATRIX                            ##
#########################################################################
kmers_table_path = kmers_table.relative_to(Path(dir_jupyter).resolve().parent.parent)
if "KMERS_MODULE" in snakemake.params.workflow_steps:
    texte_intro = f"""

# Kmers matrix 

iKISS counts the kmers of every sample with KMC [@kokot_kmc_2017] and builds a binary table of kmers with [kmersGWAS](https://github.com/voichek/kmersGWAS) [@voichek_identifying_2020].

This binary file is {kmers_table_path}.

"""
    ### kmers_table
    texte_kmers_table = f"""\

## Kmers table 

Absence/presence table is split in several ones. 

Here you can see how many kmers are in each bim file. 

    """
    code_kmers_table = f"""\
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
            df = pd.DataFrame(list(zip(bims, nb_lines)), columns =['bim_name', 'nb_kmers'])
    total_kmers = df['nb_kmers'].sum()    

    print (f'The total number of kmers obtained is {{total_kmers:,}}')

    df.style.format(thousands=" ", precision=2)
    """
    texte_bam_stats = f"""        
        
## Kmers mapping global stats

Kmers are mapped on the reference with bwa [@bwa] or bwa-mem2 [@bwamem2] and the alignments are
handled with samtools [@samtools].
 
You can find here some statistical about mapping of all kmers on the reference.

"""
    code_bam_stats = f"""\
import pandas as pd
    
file = "{kmers_matrix_mapping_stats}"
columns=["QC-passed_reads", "QC-failed_reads ", "category_names"]
data = pd.read_csv(file, delimiter="\\t", header=None, names=columns)
data.style.format(thousands=" ", precision=2)

"""
    texte_global_matrix_with_annotation = f"""

## Kmers intersection global stats
 
You can find here some statistical about features intersection of all kmers on the reference,
computed with bedtools [@bedtools]
"""
    code_global_matrix_with_annotation = f"""\
        import pandas as pd
        
        file = "{kmers_matrix_intersect_stats}"
        data = pd.read_csv(file, delimiter="\\t")
        data.style.format(thousands=" ", precision=2)
        """

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_intro))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_kmers_table))
    nb['cells'].append(nbf.v4.new_code_cell(code_kmers_table))


    if "MAPPING_KMERS" in snakemake.params.workflow_steps and 'PCADAPT' not in snakemake.params.methods_steps and 'LFMM' not in snakemake.params.methods_steps:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_bam_stats))
        nb['cells'].append(nbf.v4.new_code_cell(code_bam_stats))

        if "INTERSECT" in snakemake.params.workflow_steps and 'PCADAPT' not in snakemake.params.methods_steps and 'LFMM' not in snakemake.params.methods_steps:
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_global_matrix_with_annotation))
            nb['cells'].append(nbf.v4.new_code_cell(code_global_matrix_with_annotation))

    reads_ipynb = f"{dir_jupyter}/matrix_kmers.ipynb"
    with open(reads_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()
    options.append("    - matrix_kmers.qmd")

#########################################################################
##                             SNMF                                 ##
#########################################################################
if "SNMF" in snakemake.params.workflow_steps:
    texte_snmf = f"""\
# SNMF

iKISS uses [snmf](http://membres-timc.imag.fr/Olivier.Francois/LEA/files/LEA_snmf.html) [@snmf], from the LEA package [@lea], to analyze population genetic structure using directly variation from reads.

"""
    # a template filled with the snmf projects of the run: the report shows the plots of the
    # pipeline, this template is there to choose K and redraw the barplots
    snmf_projects = sorted(str(project) for project in plots_snmf.glob("*_SNMF/kmer.snmfProject"))
    snmf_parameters = f"""# the snmf projects of the run, one per kmer segment analysed by iKISS
snmf_projects <- c({', '.join(f'"{project}"' for project in snmf_projects)})
snmf_project <- snmf_projects[1]
samples_file <- "{snakemake.params.samples_file}"
k_min <- {snakemake.params.k_min}
k_max <- {snakemake.params.k_max}
best_k <- {snakemake.params.best_k}"""
    snmf_template = fill_template(snakemake.params.snmf_template, snmf_parameters, "snmf_manipulation.qmd")

    texte_plot_snmf = f"""\
### Plots

Cross-entropy of the SNMF runs and ancestry proportions of the samples, on the segments drawn by iKISS.

{embed_plots(plots_snmf, pattern="*/*.png")}

The plots are also in `{plots_snmf}`, next to the snmf projects.

If you want to go further than these plots, iKISS wrote the quarto template
[`{snmf_template}`]({snmf_template}) next to this report, with the paths of your run already filled
in: it reloads the snmf object with the `load.snmfProject` LEA R function, so you can choose K and
redraw the ancestry proportions of your populations from the variations found in the reads (k-mers).
See the [LEA SNMF doc](http://membres-timc.imag.fr/Olivier.Francois/LEA/files/LEA_snmf.html).

    """

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_snmf))
    #nb['cells'].append(nbf.v4.new_code_cell(texte_plot_snmf))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_plot_snmf))

    # writing snmf results into an ipynb
    snmf_ipynb = f"{dir_jupyter}/snmf.ipynb"
    with open(snmf_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()
    options.append("    - snmf.qmd")

#########################################################################
##                             PCADAPT                                 ##
#########################################################################

if "PCADAPT" in snakemake.params.workflow_steps:
    texte_pcadapt = f"""\
# PCADAPT

iKISS uses [pcadapt](https://cran.r-project.org/web/packages/pcadapt/index.html) [@luu_pcadapt_2017; @prive_performing_2020] to detect significant kmers under selection.

Kmers under selection detected by pcadapt are summary here.

"""
    code_pcadapt = f"""\
from pathlib import Path, PurePosixPath
import pandas as pd
import subprocess

file = []
nb_lines = []
source = Path("{outliers_pcadapt}")
file_name = source.stem
command = ["wc", "-l", source]
process = subprocess.Popen(command, stdout=subprocess.PIPE)
data = process.communicate()
lines = int(str(data[0]).strip().split(' ')[0].removeprefix('b').removeprefix("\'"))
file.append(file_name)
nb_lines.append(lines)
df = pd.DataFrame(list(zip(file, nb_lines)), columns =['file', 'nb_kmers'])
df.style.format(thousands=" ", precision=2)
"""

    texte_pcadapt_bis = f"""\

### Plots 

Projection onto PC1 and PC2, Manhattan plot, Q-Q plot and statistical distribution of the pvalues,
on the segments drawn by iKISS (the pvalues are the ones of the segment, before the genome-wide correction).

{embed_plots(plots_pcadapt)}

The plots are also in `{plots_pcadapt}`.
    """

    ##################################### OUTLIERS PCADAPT  ######################################

    texte_pcadapt_position = f"""\

## outliers and mapping 
Some statistics about direct mapping of kmers versus {snakemake.params["ref"]}.
    """

    code_pcadapt_position = f"""
from pathlib import Path, PurePosixPath
import pandas as pd
file = Path("{stats_pcadapt}")
file = Path(file).resolve()
name = 'KMERS_AND_POSITIONS'
stats_df = pd.read_csv(file, sep='\t').set_index('metric')
stats_df.columns = ['INFO']
stats_df.style.format(thousands=" ", precision=2)
"""

    ##################################### INTERSECT OUTLIERS PCADAPT  ######################################

    texte_pcadapt_intersect_outliers = f"""\

### Outliers and annotation 

Kmers detected by PCADAPT were mapped and intersected with an annotated reference using bedtools [@bedtools].  

    """

    code_pcadapt_intersect_outliers = f"""
from pathlib import Path, PurePosixPath
import pandas as pd
import subprocess

file = []
nb_lines = []
source = Path("{stats_outliers_pcadapt}")
file_name = source.stem
command = ["wc", "-l", source]
process = subprocess.Popen(command, stdout=subprocess.PIPE)
data = process.communicate()
lines = int(str(data[0]).strip().split(' ')[0].removeprefix('b').removeprefix("\'"))
file.append(file_name)
nb_lines.append(lines)
df = pd.DataFrame(list(zip(file, nb_lines)), columns =['file', 'nb_features'])
df.style.format(thousands=" ", precision=2)
"""

    ##################################### ASSEMBLY PCADAPT  ######################################

    texte_pcadapt_assembly = f"""\

## Assembly kmers under selection 

Outlier kmers are assembled into contigs with mergeTags [@mergetags], from the DE-kupl suite [@dekupl].

Distribution of contigs assembled using kmers under selection detected by PCADAPT in {contigs_pcadapt_csv}.
"""

    code_pcadapt_assembly = f"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.read_csv("{contigs_pcadapt_csv}", delimiter='\\t')
len(df)

df['len_contig']=df['contig'].apply(len)
df[df['len_contig'] >= {contig_size}]
nb_contigs_user = len(df[df['len_contig'] >= {contig_size}])
print (f'nb contigs selected by contig_size parametter given by user : {{nb_contigs_user}}')

for i in range(0, max(df["len_contig"]), 100):
    start=int(i)
    stop=int(start+100)
    cmd=(len(df[(df["len_contig"]>start) & (df["len_contig"]<stop)]))
    print(f"interval {{start}}-{{stop}}\\t{{cmd}}")

# setting the dimensions of the plot
ax = plt.subplots(figsize=(15, 6))
df2=(df[(df["len_contig"]>0) & (df["len_contig"]<(max(df["len_contig"])+100))])
sns.histplot(data=df2, x="len_contig", log_scale=False, bins=100, stat="count")

# setting the dimensions of the plot
ax = plt.subplots(figsize=(15, 6))
df2=(df[(df["len_contig"]>{contig_size}) & (df["len_contig"]<(max(df["len_contig"])+100))])
sns.histplot(data=df2, x="len_contig", log_scale=False, bins=20, stat="count") 
"""

    ##################################### INTERSECT CONTIGS PCADAPT  ######################################

    texte_pcadapt_intersect = f"""\

### Contigs and annotation


    """
    code_texte_pcadapt_intersect = f"""\
from pathlib import Path, PurePosixPath
import pandas as pd
import subprocess

file = []
nb_lines = []
source = Path("{stats_contigs_pcadapt}")
file_name = source.stem
command = ["wc", "-l", source]
process = subprocess.Popen(command, stdout=subprocess.PIPE)
data = process.communicate()
lines = int(str(data[0]).strip().split(' ')[0].removeprefix('b').removeprefix("\'"))
file.append(file_name)
nb_lines.append(lines)
df = pd.DataFrame(list(zip(file, nb_lines)), columns =['file', 'nb_features'])
df.style.format(thousands=" ", precision=2)
    """

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt))
    nb['cells'].append(nbf.v4.new_code_cell(code_pcadapt))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_bis))
    if "MAPPING_KMERS" in snakemake.params.workflow_steps:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_position))
        nb['cells'].append(nbf.v4.new_code_cell(code_pcadapt_position))
        if "INTERSECT" in snakemake.params.workflow_steps:
        #if "stats_outliers" in snakemake.input.keys():
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_intersect_outliers))
            nb['cells'].append(nbf.v4.new_code_cell(code_pcadapt_intersect_outliers))
    if "ASSEMBLY_KMERS" in snakemake.params.workflow_steps:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_assembly))
        nb['cells'].append(nbf.v4.new_code_cell(code_pcadapt_assembly))
        if "INTERSECT" in snakemake.params.workflow_steps:
        #if "stats_contigs" in snakemake.input.keys():
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_pcadapt_intersect))
            nb['cells'].append(nbf.v4.new_code_cell(code_texte_pcadapt_intersect))

    # writing pcadapt results into an ipynb
    pcadapt_ipynb = f"{dir_jupyter}/pcadapt.ipynb"
    with open(pcadapt_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()

    #options="    - pcadapt.qmd"
    options.append("    - pcadapt.qmd")

#########################################################################
##                             LFMM                                    ##
#########################################################################

if "LFMM" in snakemake.params.workflow_steps:
    # copied next to the qmd files: quarto does not follow resources outside REPORT/QMD
    phenotype_pca_html_path = phenotype_pca_html.name
    if phenotype_pca_html.is_file():
        shutil.copy(phenotype_pca_html, Path(snakemake.params.book_dir_qmd) / phenotype_pca_html_path)
    # selected,db, with mapping stats . LOGS/11.OUTLIERS_LFMM_POSITION/OUTLIERS_POSITION.e
    texte_lfmm = f"""\
# LFMM 

iKISS uses [lfmm](https://bcm-uga.github.io/lfmm/) [@lfmm] to detect significant kmers associated with a phenotype.

Number of kmers under selection detected by lfmm are summary here.

    """
    code_lfmm = f"""\
from pathlib import Path, PurePosixPath
import pandas as pd
import subprocess

file = []
nb_lines = []
source = Path("{outliers_lfmm}")
file_name = source.stem
command = ["wc", "-l", source]
process = subprocess.Popen(command, stdout=subprocess.PIPE)
data = process.communicate()
lines = int(str(data[0]).strip().split(' ')[0].removeprefix('b').removeprefix("\'"))
file.append(file_name)
nb_lines.append(lines)
df = pd.DataFrame(list(zip(file, nb_lines)), columns =['file', 'nb_kmers'])
df.style.format(thousands=" ", precision=2)
    """
    texte_lfmm_bis = f"""\
### Plots 

Manhattan plot and Q-Q plot of the segments drawn by iKISS (pvalues of the segment, before the
genome-wide correction).

{embed_plots(plots_lfmm)}

The plots are also in `{plots_lfmm}`.

    """

    ##################################### PHENOTYPE ANALYSYS LFMM  ###############################

    texte_lfmm_phenotype_pca = f"""\

### Phenotype PCA 

PCA complexity reduction was done in phenotype data in the iKISS package. 

Steps are described in the [html phenotype report]({phenotype_pca_html_path}).
"""

    ##################################### OUTLIERS LFMM  ######################################

    texte_lfmm_position = f"""\

## Outliers and mapping

Some statistics about direct mapping of kmers versus {snakemake.params.ref}.
    """

    code_lfmm_position = f"""
from pathlib import Path, PurePosixPath
import pandas as pd
file = Path("{stats_lfmm}")
file = Path(file).resolve()
name = 'KMERS_AND_POSITIONS'
stats_df = pd.read_csv(file, sep='\t').set_index('metric')
stats_df.columns = ['INFO']
stats_df.style.format(thousands=" ", precision=2)
    """

    ##################################### INTERSECT OUTLIERS LFMM  ######################################

    texte_lfmm_intersect_outliers = f"""\

### Outliers and annotation 

Kmers detected by LFMM were mapped and intersected with the annotation using bedtools [@bedtools].

    """

    code_lfmm_intersect_outliers = f"""
from pathlib import Path, PurePosixPath
import pandas as pd
import subprocess

file = []
nb_lines = []
source = Path("{stats_outliers_lfmm}")
file_name = source.stem
command = ["wc", "-l", source]
process = subprocess.Popen(command, stdout=subprocess.PIPE)
data = process.communicate()
lines = int(str(data[0]).strip().split(' ')[0].removeprefix('b').removeprefix("\'"))
file.append(file_name)
nb_lines.append(lines)
df = pd.DataFrame(list(zip(file, nb_lines)), columns =['file', 'nb_features'])
df.style.format(thousands=" ", precision=2)
"""

    ################################# ASSEMBLY LFMM ########################################
    texte_lfmm_assembly = f"""\

## Assembly kmers lfmm 

Distribution of contigs assembled using significant kmers detected by LFMM in {contigs_lfmm_csv} file.
"""

    code_lfmm_assembly = f"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt


df = pd.read_csv("{contigs_lfmm_csv}", delimiter='\\t')
len(df)

df['len_contig']=df['contig'].apply(len)
df[df['len_contig'] >= {contig_size}]
nb_contigs_user = len(df[df['len_contig'] >= {contig_size}])
print (f'nb contigs selected by contig_size parametter given by user : {{nb_contigs_user}}')

for i in range(0, max(df["len_contig"]), 100):
    start=int(i)
    stop=int(start+100)
    cmd=(len(df[(df["len_contig"]>start) & (df["len_contig"]<stop)]))
    print(f"interval {{start}}-{{stop}}\\t{{cmd}}")

# setting the dimensions of the plot
ax = plt.subplots(figsize=(15, 6))
df2=(df[(df["len_contig"]>0) & (df["len_contig"]<(max(df["len_contig"])+100))])
sns.histplot(data=df2, x="len_contig", log_scale=False, bins=100, stat="count")

# setting the dimensions of the plot
ax = plt.subplots(figsize=(15, 6))
df2=(df[(df["len_contig"]>{contig_size}) & (df["len_contig"]<(max(df["len_contig"])+100))])
sns.histplot(data=df2, x="len_contig", log_scale=False, bins=20, stat="count") """

    ##################################### INTERSECT CONTIGS LFMM  ######################################

    texte_lfmm_intersect = f"""\

### Contigs and annotation

    """
    code_texte_lfmm_intersect = f"""\
from pathlib import Path, PurePosixPath
import pandas as pd
import subprocess

file = []
nb_lines = []
source = Path("{stats_contigs_lfmm}")
file_name = source.stem
command = ["wc", "-l", source]
process = subprocess.Popen(command, stdout=subprocess.PIPE)
data = process.communicate()
lines = int(str(data[0]).strip().split(' ')[0].removeprefix('b').removeprefix("\'"))
file.append(file_name)
nb_lines.append(lines)
df = pd.DataFrame(list(zip(file, nb_lines)), columns =['file', 'nb_kmers'])
df.style.format(thousands=" ", precision=2)
    """

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm))
    nb['cells'].append(nbf.v4.new_code_cell(code_lfmm))
    if not "" in snakemake.params.phenotype:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_phenotype_pca))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_bis))
    if "MAPPING_KMERS" in snakemake.params.workflow_steps:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_position))
        nb['cells'].append(nbf.v4.new_code_cell(code_lfmm_position))
        if "INTERSECT" in snakemake.params.workflow_steps:
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_intersect_outliers))
            nb['cells'].append(nbf.v4.new_code_cell(code_lfmm_intersect_outliers))
    if "ASSEMBLY_KMERS" in snakemake.params.workflow_steps:
        nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_assembly))
        nb['cells'].append(nbf.v4.new_code_cell(code_lfmm_assembly))
        if "INTERSECT" in snakemake.params.workflow_steps:
            nb['cells'].append(nbf.v4.new_markdown_cell(texte_lfmm_intersect))
            nb['cells'].append(nbf.v4.new_code_cell(code_texte_lfmm_intersect))


    # writing lfmm results into an ipynb
    lfmm_ipynb = f"{dir_jupyter}/lfmm.ipynb"
    with open(lfmm_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()

    options.append("    - lfmm.qmd")

#########################################################################
##                         SEX DETECTION                               ##
#########################################################################

if "SEX_DETECTION" in snakemake.params.workflow_steps:
    sex_kmers_file = snakemake.input["sex_kmers"]
    contigs_sex_file = snakemake.input["contigs_sex_kmers"]

    texte_sex = f"""\
# Sex detection

The kmers associated with the column `{snakemake.params.sex_column}` of the phenotype file are the
ones LFMM finds significant for it, with the same correction over all the kmers as the other
phenotypes. Their presence/absence pattern is read from the kmers table with
[kmersGWAS](https://github.com/voichek/kmersGWAS) [@voichek_identifying_2020], and each of them is
classified with its frequency in each sex:

- **MALE**: present in at least {snakemake.params.sex_min_freq} of the samples
  `{snakemake.params.sex_column} = {snakemake.params.sex_male}` and in at most
  {snakemake.params.sex_max_freq} of the samples `{snakemake.params.sex_column} = {snakemake.params.sex_female}`
- **FEMALE**: the other way round
- **NONE**: neither

`M1` and `F1` are those frequencies, `nM1` and `nF1` the number of samples of each sex carrying the
kmer.
"""

    code_sex_counts = f"""\
import pandas as pd

sex_kmers = pd.read_csv("{sex_kmers_file}", sep='\t')
counts = sex_kmers['class'].value_counts().rename_axis('class').reset_index(name='nb_kmers')
counts.style.format(thousands=" ", precision=2)
"""

    texte_sex_plot = f"""\
### Frequency in each sex

Every dot is a kmer: the sex specific ones are in the upper left and lower right corners.
"""

    code_sex_plot = f"""\
import matplotlib.pyplot as plt
import seaborn as sns

# a run can give millions of kmers: a sample of them is enough to see the cloud
plot_data = sex_kmers.sample(n=min(len(sex_kmers), 50000), random_state=42)
figure, axes = plt.subplots(figsize=(7, 6))
sns.scatterplot(data=plot_data, x="M1", y="F1", hue="class", s=12, linewidth=0,
                hue_order=["MALE", "FEMALE", "NONE"], palette=["#1f4e79", "#b2182b", "#bbbbbb"],
                ax=axes)
axes.set_xlabel("frequency in the males (M1)")
axes.set_ylabel("frequency in the females (F1)")
axes.set_title(f"{{len(plot_data):,}} of the {{len(sex_kmers):,}} kmers associated with the sex")
plt.tight_layout()
plt.show()
"""

    texte_sex_contigs = f"""\
### Contigs carrying the sex kmers

The MALE and the FEMALE kmers are mapped with bwa [@bwa] on the contigs assembled from the LFMM
outliers, and `samtools coverage` [@samtools] counts how many of each sex every contig carries.
`z_male` and `z_female` are the z-scores of those counts over all the contigs: a contig of a sex
specific region stands out on one of them and not on the other.

The ten contigs with the highest `z_male`, then the ten with the highest `z_female`:
"""

    code_sex_contigs = f"""\
contigs_sex = pd.read_csv("{contigs_sex_file}", sep='\t')
top = pd.concat([contigs_sex.nlargest(10, "z_male"), contigs_sex.nlargest(10, "z_female")])
top.style.format(thousands=" ", precision=3)
"""

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_sex))
    nb['cells'].append(nbf.v4.new_code_cell(code_sex_counts))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_sex_plot))
    nb['cells'].append(nbf.v4.new_code_cell(code_sex_plot))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_sex_contigs))
    nb['cells'].append(nbf.v4.new_code_cell(code_sex_contigs))

    sex_ipynb = f"{dir_jupyter}/sex.ipynb"
    with open(sex_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()

    options.append("    - sex.qmd")

#########################################################################
##                         GENOME OFFSET                               ##
#########################################################################

if "GENOME_OFFSET" in snakemake.params.workflow_steps:
    genome_offset_dir = Path(snakemake.params.genome_offset_dir)
    all_models_file = snakemake.input["genome_offset"]
    models = list(snakemake.params.genome_offset_models)

    texte_offset = f"""\
# Genome offset

The genomic offset measures how far the samples are from the genotype/climate association they
have today, once the climate has changed: it is computed with `genetic.offset` of LEA [@lea; @gain_quantitative_2023] on the kmers LFMM associated with the phenotype, with K = {snakemake.params.genome_offset_k}
latent factors.

The climatic space is the PCA of the reference climate; the past and the future climates of each
model are projected into it, and the offset is computed between the reference and the future
climate. A high offset is a sample whose local climate moves away from the one its genotype is
associated with.

{len(models)} climate scenario(s): {', '.join(models)}.
"""

    code_offset_table = f"""\
import pandas as pd

offsets = pd.read_csv("{all_models_file}", sep='\t')
offsets.head(20).style.format(thousands=" ", precision=4)
"""

    texte_offset_models = f"""\
### The models compared

Mean offset of every sample over the models, and the offset of each model. A sample high for every
model is a robust result, one that stands out for a single model is not.
"""

    code_offset_models = f"""\
import matplotlib.pyplot as plt

models = {models}
# the samples with the highest mean offset first, at most 30 of them to stay readable
top = offsets.head(30).set_index("accession")
axes = top[models].plot.bar(figsize=(12, 5), width=0.8)
axes.set_xlabel("")
axes.set_ylabel("genomic offset")
axes.set_title("genomic offset of each sample, by climate scenario")
axes.legend(title="model", fontsize=8)
plt.xticks(rotation=90, fontsize=7)
plt.tight_layout()
plt.show()
"""

    plots_by_model = ""
    for model in models:
        plots_by_model += f"""
### {model}

{embed_plots(genome_offset_dir / model)}
"""

    texte_offset_plots = f"""\
### Plots of each scenario

The cumulated variance of the climate PCA, the projections of the three climates into it, the
offset of every sample and its map (the extent comes from the coordinates of the samples).
{plots_by_model}
The files are in `{genome_offset_dir}`, with the climatic variables kept for the PCA and the
samples left out of the offset.
"""

    nb['cells'].append(nbf.v4.new_markdown_cell(texte_offset))
    nb['cells'].append(nbf.v4.new_code_cell(code_offset_table))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_offset_models))
    nb['cells'].append(nbf.v4.new_code_cell(code_offset_models))
    nb['cells'].append(nbf.v4.new_markdown_cell(texte_offset_plots))

    offset_ipynb = f"{dir_jupyter}/genome_offset.ipynb"
    with open(offset_ipynb, 'w') as f:
        nbf.write(nb, f)
    nb = nbf.v4.new_notebook()

    options.append("    - genome_offset.qmd")

#########################################################################
##                          MANHATTAN PLOTS                            ##
#########################################################################

if "MAPPING_KMERS" in snakemake.params.workflow_steps and snakemake.params.methods_steps:
    manhattan_parameters = f"""positions_files = {files_by_method(snakemake.params.positions_by_method)}
by_chrom_files = {files_by_method(snakemake.params.by_chrom_by_method)}
# sequences of the reference to draw (PARAMS/MAPPING_KMERS/PLOT_CHROMOSOMES); empty: iKISS chooses
plot_chromosomes = {list(snakemake.params.plot_chromosomes)}
# how many sequences iKISS draws at most when plot_chromosomes is empty
max_contigs = {snakemake.params.max_contigs}"""
    fill_template(snakemake.params.manhattan_template, manhattan_parameters, "manhattan.qmd")
    options.append("    - manhattan.qmd")

######### QUARTO YML #############

# ADAPTING _quarto.yml
options = '\n'.join(options)
#print (options)
with open(quarto_yml, 'r') as q:
    txt = q.read()
txt = txt.replace("    OPTIONS", options)

#writing in _quarto.yml conf to Book
with open (new_quarto_yml, 'w') as out:
    out.write(txt)

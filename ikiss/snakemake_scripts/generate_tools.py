#!/usr/bin/env python3

import nbformat as nbf
from pathlib import Path
from datetime import datetime

nb = nbf.v4.new_notebook()
nb['cells'] = []

date_time = datetime.now()

#f"{output_dir}REPORT/QMD/about_workflow.ipynb"
jupyter = Path(snakemake.output.about_ipynb)
name_jupyter = jupyter.stem
dir_jupyter = jupyter.parent
jupyter = jupyter.resolve().as_posix()

header = """---
format: 
  html:
    code-fold: false
    toc: true
    toc-depth: 3
    toc-expand: 2
jupyter: python3
execute: 
  echo: false
  warning: false
  message: false
  error: false
  cache: false
---
"""

nb['cells'].append(nbf.v4.new_markdown_cell(header))

text = """
# About Workflow 

## Version of tools used

iKISS runs KMC [@kokot_kmc_2017] and kmersGWAS [@voichek_identifying_2020] to count the kmers and
build the kmer table, bwa [@bwa] or bwa-mem2 [@bwamem2] and samtools [@samtools] to map them,
seqkit [@seqkit] and seqtk [@seqtk] to handle the sequences, bedtools [@bedtools] to intersect them
with the annotation and mergeTags [@mergetags; @dekupl] to assemble the outliers.
"""

code_version = f"""
import pandas as pd
from pathlib import Path
from IPython.display import display, Markdown

# create a sample DataFrame
df = pd.read_csv('{snakemake.params.versions}', index_col=False)
df.sort_values(by=df.columns[0], axis=0, inplace=True)

# print the DataFrame
Markdown(df.to_markdown(index=False))
"""
nb['cells'].append(nbf.v4.new_markdown_cell(text))

nb['cells'].append(nbf.v4.new_code_cell(code_version))

text = f"""
## Rulegraph

```{{dot}}
//| label: fig-rulegraph
//| fig-cap: "Rules of the workflow"
//| fig-width: 12
//| fig-height: 9
//| file: {Path(snakemake.input.dag).name}
```

## Config file Parameters

```yaml
{snakemake.params.config_yaml}
```
"""

nb['cells'].append(nbf.v4.new_markdown_cell(text))

with open(jupyter, 'w') as f:
    nbf.write(nb, f)

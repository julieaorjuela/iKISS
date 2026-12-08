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

text = f"""
# About Workflow

The tools iKISS ran, the configuration and the graph of its rules.

## Versions of the tools

"""

code_version = f"""
import pandas as pd
from pathlib import Path
from IPython.display import display, Markdown

df = pd.read_csv('{snakemake.params.versions}', index_col=False)
df.columns = [name.strip() for name in df.columns]
for column in df.columns:
    df[column] = df[column].fillna("").astype(str).str.strip()
df["Secondary"] = df["Secondary"].replace("None", "")
# sorted on the names, before they become links and a "[" decides the order
df = df.sort_values(by=["Tool", "Secondary"])

# the name of the tool links to its entry of the references page, as everywhere in the report:
# the link is put on the secondary tool when the line has one, since the citation is its own
def linked(name, key):
    return f"[{{name}}](references.qmd#ref-{{key}})" if name and key else name

import re

# one line per tool: the secondary name when there is one (R runs LEA, pcadapt...), the same tool
# listed twice (bwa for flagstats) only once
keys = df["citation"].str.lstrip("@")
names = [secondary or tool for tool, secondary in zip(df["Tool"], df["Secondary"])]
# the number alone: "bedtools v2.31.1" and "Version: 0.7.19-r1273" become 2.31.1 and 0.7.19-r1273
def number(version):
    found = re.search(r"\\d+(?:\\.\\d+)+[\\w.-]*", version)
    return found.group(0) if found else version
table = pd.DataFrame({{"name": names, "key": keys, "version": df["Version"].map(number)}})
table = table.drop_duplicates(subset=["name", "version"])
table = table.assign(order=table["name"].str.lower()).sort_values("order")
df = pd.DataFrame({{"Tool": [linked(name, key) for name, key in zip(table["name"], table["key"])],
                    "Version": table["version"]}})

# each name links to its entry of the references page
Markdown(df.to_markdown(index=False))
"""
nb['cells'].append(nbf.v4.new_markdown_cell(text))

nb['cells'].append(nbf.v4.new_code_cell(code_version))

text = f"""
## Configuration and rules

::: {{.callout-note collapse="true"}}
## Configuration

After the checks of iKISS (`config_corrected.yaml` of the output directory).

```yaml
{snakemake.params.config_yaml}
```
:::

::: {{.callout-note collapse="true"}}
## Graph of the rules

```{{dot}}
//| label: fig-rulegraph
//| fig-cap: "Rules of the workflow"
//| fig-width: 12
//| fig-height: 9
//| file: {Path(snakemake.input.dag).name}
```
:::
"""

nb['cells'].append(nbf.v4.new_markdown_cell(text))

with open(jupyter, 'w') as f:
    nbf.write(nb, f)

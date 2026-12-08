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

The configuration iKISS ran with, the versions of its tools and the graph of its rules.

::: {{.callout-note collapse="true"}}
## Configuration

After the checks of iKISS (`config_corrected.yaml` of the output directory).

```yaml
{snakemake.params.config_yaml}
```
:::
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

keys = df["citation"].str.lstrip("@")
df["Tool"] = [linked(tool, "" if secondary else key) or tool
              for tool, secondary, key in zip(df["Tool"], df["Secondary"], keys)]
df["Secondary"] = [linked(secondary, key) for secondary, key in zip(df["Secondary"], keys)]
df = df.drop(columns=["citation"])

# folded like the configuration: each name links to its entry of the references page
Markdown("\\n".join(['::: {{.callout-note collapse="true"}}', "## Versions of the tools", "",
                      df.to_markdown(index=False), ":::"]))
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
"""

nb['cells'].append(nbf.v4.new_markdown_cell(text))

with open(jupyter, 'w') as f:
    nbf.write(nb, f)

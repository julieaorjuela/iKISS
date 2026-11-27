import nbformat as nbf
import argparse
from pathlib import Path, PurePosixPath


nb = nbf.v4.new_notebook()
nb['cells'] = []

parser = argparse.ArgumentParser()
parser.add_argument("-v", "--verbose", help="increase output verbosity", action="store_true")
parser.add_argument("-p", "--phenotype_file", help="phenotype file with variables continuos", type=str)
parser.add_argument("-o", "--output_file", help="output file", type=str)
parser.add_argument("-s", "--samples", help="SAMPLES_FILE: the PCA is fitted on these samples only (default: every line)", type=str, default="")
parser.add_argument("-e", "--exclude_column", help="column kept out of the PCA and added back next to the PCs (the sex column of SEX_DETECTION)", type=str, default="")
parser.add_argument("--max-pairplot", help="most variables a pairplot is drawn for: it holds one panel per pair of variables, so a climatic phenotype file would make hundreds of them", type=int, default=8)
parser.add_argument("--max-labels", help="most variables named on the biplot: over that, only the ones with the longest arrow are, the others would pile up on each other", type=int, default=12)

args = parser.parse_args()
exclude = [args.exclude_column] if args.exclude_column else []
pheno = args.phenotype_file
pheno = Path(pheno).resolve()
samples_file = f"{Path(args.samples).resolve()}" if args.samples else ""
name_pheno = PurePosixPath(pheno).stem
dir_pheno = PurePosixPath(pheno).parent

jupyter = args.output_file
jupyter = f"{Path(jupyter).resolve()}"
name_jupyter = PurePosixPath(jupyter).stem
dir_jupyter = PurePosixPath(jupyter).parent
csv = f"{dir_jupyter}/{name_jupyter}.csv"

texte = f"""\
# PCA from phenotype 
This is an auto-generated jupyter notebook from iKISS package. """
code = f"""\
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.backends.backend_pdf import PdfPages
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA"""

nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
Variables declaration """

code = f"""\
pheno = "{pheno}"
# SAMPLES_FILE (empty: every line)
samples_file = "{samples_file}"
name_pheno = "{name_pheno}"
dir_pheno = "{dir_pheno}"
# columns of the phenotype file iKISS does not reduce (the sex column of SEX_DETECTION)
exclude = {exclude} """
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
Phenotype file loading by pandas, restricted to the samples of the run """
code = f"""\
# as text: lines outside the run are not checked. Holes are '' and NA, as in lfmm.R
df = pd.read_csv(pheno, delimiter='\\t', header=0, dtype=str, keep_default_na=False, na_values=['NA', ''])
if samples_file:
    # fit on the analysed samples only, extra lines would move the axes and n_components
    analysed = pd.read_csv(samples_file, sep='\\t', dtype=str)['accession_id']
    surplus = int((~df['accession_id'].isin(analysed)).sum())
    print(f"{{surplus}} line(s) of the phenotype file are not samples of the run and are left out")
    df = df[df['accession_id'].isin(analysed)].reset_index(drop=True)
df.head() """
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
# show features with count of NaN values

NaN by variable in the phenotype file """
code = f"""\
s = df.isnull().sum()
s = s.sort_values(ascending=False)
s = s[s > 0] 
s """
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
Dropping the samples with a hole: they leave LFMM, and iKISS names them when it starts
(samples_summary.yaml) """
code = f"""\
# module.py announces the samples dropped here
df = df.dropna().reset_index(drop=True)
# numbers after dropna, so a sex coded 1/2 stays integer (sex_kmers.py compares text)
for column in df.columns.drop('accession_id'):
    df[column] = pd.to_numeric(df[column])
df.shape """
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
## Pearson correlation

headmap """
code = f"""\
# the variables are every column but accession_id and the ones kept out of the PCA, whatever
# their position in the file: a phenotype file can hold two columns as well as twenty
numbers = df.drop(columns=['accession_id']).apply(pd.to_numeric, errors='coerce').dropna(axis=1, how='all')
variables = [column for column in numbers.columns if column not in exclude]
print(f"{{len(variables)}} variable(s) to reduce: {{variables}}")
if not variables:
    print("nothing to correlate")
else:
    # the figure follows the number of variables instead of being a fixed 24 by 24 inches
    side = max(5, min(14, 0.55 * len(variables) + 3))
    fig1 = plt.figure(figsize=(side, side))
    plt.title('Pearson correlation of the variables', y=1.03, size=12)
    # the value in every cell is unreadable past a score of variables, and there can be many
    sns.heatmap(numbers[variables].corr(), linewidths=0.3, vmax=1.0, square=True, cmap='coolwarm',
                linecolor='white', annot=len(variables) <= 20, annot_kws={{"size": 7}},
                cbar_kws={{"shrink": 0.6}})
    plt.xticks(fontsize=8)
    plt.yticks(fontsize=8)
    plt.tight_layout()"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
## Pearson correlation

pairplot"""
code = f"""\
# one panel per pair of variables: {args.max_pairplot} variables already make
# {args.max_pairplot * args.max_pairplot} of them, and a climatic phenotype file would make
# hundreds, unreadable and slow enough to time the notebook out. The heatmap above says the same
if not variables:
    print("no numeric column to plot")
elif len(variables) > {args.max_pairplot}:
    print(f"{{len(variables)}} variables is too many for a pairplot ({args.max_pairplot} at most): "
          "the correlation heatmap above covers them")
else:
    fig2 = sns.pairplot(data=numbers[variables])
    plt.style.use('ggplot') """

nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))


texte = f"""\
## PCA using given variable in phenotype.txt file

We remove accession_id column, and the columns iKISS does not reduce (the sex column of
SEX_DETECTION): they are added back next to the components, LFMM tests them as they are. """
code = f"""\
missing = [column for column in exclude if column not in df.columns]
if missing:
    raise ValueError(f"column(s) to keep out of the PCA absent from the phenotype file: {{missing}}")
X = df.drop(['accession_id'] + exclude, axis=1)
if X.shape[1] == 0:
    raise ValueError(
        "there is no variable to reduce in the phenotype file: it only holds accession_id"
        + (f" and {{exclude}}, kept out of the PCA" if exclude else "")
        + ". Set PARAMS/LFMM/PHENOTYPE_PCA_ANALYSIS to false, LFMM then uses the phenotype file as it is.")
print(X.head())"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))


texte = f"""\
## Z-score the feature (optional) """
code = f"""\
modelStd = StandardScaler()
modelStd.fit(X)
x = modelStd.transform(X)
# x sont les zscores transformés
x"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
### Fit PCA with the whole of dimensions"""
code = f"""\
pca = PCA()
model = pca.fit(x)"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))



texte = f"""\
### variance in each axe of PCA"""
code = f"""\
pca.explained_variance_ratio_.shape[0]"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
### cumulated PCA variance """
code = f"""\
pca.explained_variance_ratio_.cumsum()*100"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
Cumulated variance plot"""
code = f"""\
fig3 = plt.figure(figsize=(8, 6))
plt.plot(pca.explained_variance_ratio_.cumsum())"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
Calculate automatically components"""
code = f"""\
n_components = sum(pca.explained_variance_ratio_.cumsum() < .95 ) + 1
print(f"more of 95% of the variance is explained by {{n_components}} components")"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
# plotting inertia in each axe
"""
code = f"""\
font1 = fm.FontProperties(size=12)
inertie = pd.DataFrame(pca.explained_variance_ratio_, columns=['Inertie'])
inertie['label'] = np.round(pca.explained_variance_ratio_.cumsum() * 100, 2)
inertie['Dimension'] = range(0, pca.explained_variance_ratio_.shape[0])
ndim = 8
fig4 = plt.figure(figsize=(6,4),dpi=120)

sns.set_style("whitegrid")
g = sns.barplot(x="Dimension", y='Inertie',
                data=inertie.iloc[:ndim, :],
                palette="Blues_d")
for index, row in inertie.iloc[:ndim, :].iterrows():
    g.text(row.name, row.Inertie,
           row.label,
           color='black', ha="center",
           rotation=30,
           fontproperties=font1)
plt.xlabel('Dimension', fontproperties=font1)
plt.ylabel('Inertie', fontproperties=font1)
#plt.show()
plt.style.use('ggplot') """
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
# PCA with n_components """
code = f"""\
modelPCA = PCA(n_components=n_components)
modelPCA.fit(x)
## transform of x (matrice de zscores)
df1 = pd.DataFrame(data=modelPCA.transform(x), columns=[f'Dim{{str(x+1)}}' for x in range(0, n_components)], index=df['accession_id']) 
dfPCA=pd.DataFrame.reset_index(df1)
# same rows, in the same order: the components were computed from this df
for column in exclude:
    dfPCA[column] = df[column].values
# what each component is worth, to name the axes of the plots below
variance = modelPCA.explained_variance_ratio_ * 100
dfPCA.head()"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))


texte = f"""\
Saving csv file with PCA dimensions obtained by sample (id column was added)"""
code = f"""\
dfPCA.to_csv("{csv}", index=False, sep = '\\t', header=True)"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
# pearson correlation plot from PCA variables"""
code = f"""\
fig5 = plt.figure(figsize=(6, 5))
plt.title('Pearson correlation of the components', y=1.03, size=12)
# every column of the result but accession_id: the components, then the columns kept out of the PCA
sns.heatmap(dfPCA.drop(columns=['accession_id']).corr(), linewidths=0.3, vmax=1.0, fmt='.2f',
            square=True, cmap='coolwarm', linecolor='white', annot=True, annot_kws={{"size": 7}},
            cbar_kws={{"shrink": 0.6}})
plt.xticks(fontsize=8)
plt.yticks(fontsize=8)
plt.tight_layout()
"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

texte = f"""\
# PCA representation """
code = f"""\
sns.set(font_scale=1)
font1 = fm.FontProperties(size=8)

# one variable gives one component: there is no plane to draw the samples in
if 'Dim2' not in dfPCA.columns:
    print("only one component, no Dim1 / Dim2 plot")
else:
    # lmplot makes its own figure: height and aspect are its size, in inches
    grid = sns.lmplot(x='Dim1', y='Dim2', data=dfPCA, fit_reg=False, height=5, aspect=1.5,
                      scatter_kws={{"s": 18}})
    plt.title('PCA from the phenotype file', size=12)
    plt.xlabel(f'Dim1 ({{variance[0]:.1f}} %)', size=10)
    plt.ylabel(f'Dim2 ({{variance[1]:.1f}} %)', size=10)
    # the name of every sample, unless there are too many of them to read
    if len(dfPCA) <= 60:
        for _, point in dfPCA.iterrows():
            plt.gca().text(point['Dim1'] + .02, point['Dim2'] + .02, str(point['accession_id']),
                           fontproperties=font1)
    else:
        print(f"{{len(dfPCA)}} samples: too many to write their names on the plot")
    plt.tight_layout()"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))


texte = f"""\
### Pearson for variables in new PCA dimensions """
code = f"""\
# the figure follows the number of variables and of components, it used to be 52 by 52 inches
width = max(5, min(16, 0.45 * len(X.columns) + 2))
height = max(2.5, min(10, 0.5 * modelPCA.components_.shape[0] + 1.5))
fig7 = plt.figure(figsize=(width, height))
plt.title("The weight of the variables in the new dimensions", y=1.03, size=12)
sns.heatmap(pd.DataFrame(modelPCA.components_, columns=X.columns,
                         index=[f'Dim{{i + 1}}' for i in range(modelPCA.components_.shape[0])]),
            fmt='.2f', linewidths=0.3, vmax=1.0, cmap='coolwarm', linecolor='white',
            annot=len(X.columns) <= 20, annot_kws={{"size": 7}}, cbar_kws={{"shrink": 0.6}})
plt.xticks(fontsize=8)
plt.yticks(fontsize=8, rotation=0)
plt.tight_layout() """
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))


texte = f"""\
# Biplot """

code = f"""\
# one row per variable, one column per component kept: how much each variable weighs in each of
# them, which is what the arrows of the biplot below draw
loadings = modelPCA.components_
loadings_df = pd.DataFrame(loadings.T, index=X.columns,
                           columns=[f'Dim{{i + 1}}' for i in range(loadings.shape[0])])
loadings_df.style.format(precision=3)"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))


texte = f"""\
### The weight of each variable

The samples in the plane of the two first components, with one arrow per variable: its direction
is where that variable grows, its length how much it weighs in the plane. Two arrows pointing the
same way are two variables that say the same thing, and a variable with almost no arrow is one the
two components do not carry."""

code = f"""\
if 'Dim2' not in dfPCA.columns:
    print("only one component, no plane to draw the variables in")
else:
    # the arrows are the loadings of the two first components, brought to the scale of the samples
    arrows = modelPCA.components_[:2].T
    reach = max(abs(dfPCA['Dim1']).max(), abs(dfPCA['Dim2']).max())
    scale = 0.9 * reach / np.abs(arrows).max()

    # the longest arrows are the variables the plane carries: past a score of them the names
    # cannot all be written, so only those are named
    lengths = np.hypot(arrows[:, 0], arrows[:, 1])
    named = set(np.argsort(-lengths)[:{args.max_labels}])
    if len(X.columns) > len(named):
        print(f"{{len(X.columns)}} variables: only the {args.max_labels} with the longest arrow are named")

    fig8, axis = plt.subplots(figsize=(7.5, 6.5))
    axis.scatter(dfPCA['Dim1'], dfPCA['Dim2'], s=16, color="#4C72B0", alpha=0.6, zorder=2)
    for number, (name, (dim1, dim2)) in enumerate(zip(X.columns, arrows)):
        axis.arrow(0, 0, dim1 * scale, dim2 * scale, color="#C44E52", alpha=0.85,
                   head_width=0.02 * reach, length_includes_head=True, zorder=3)
        if number not in named:
            continue
        # written past the head and away from the centre, so the names spread out instead of
        # piling up on the arrows
        axis.text(dim1 * scale * 1.04, dim2 * scale * 1.04, name, color="#C44E52", fontsize=7,
                  ha="left" if dim1 >= 0 else "right",
                  va="bottom" if dim2 >= 0 else "top", zorder=4)
    axis.margins(0.22)
    axis.axhline(0, color="grey", linewidth=0.6, zorder=1)
    axis.axvline(0, color="grey", linewidth=0.6, zorder=1)
    axis.set_xlabel(f"Dim1 ({{variance[0]:.1f}} %)", size=10)
    axis.set_ylabel(f"Dim2 ({{variance[1]:.1f}} %)", size=10)
    axis.set_title("Samples and the weight of the variables", size=12)
    axis.tick_params(labelsize=8)
    plt.tight_layout()"""
nb['cells'].append(nbf.v4.new_markdown_cell(texte))
nb['cells'].append(nbf.v4.new_code_cell(code))

with open(jupyter, 'w') as f:
    nbf.write(nb, f)

#!/usr/bin/env python
# coding: utf-8

import argparse
from pathlib import Path, PurePosixPath
import subprocess
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.backends.backend_pdf import PdfPages
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

parser = argparse.ArgumentParser()
parser.add_argument("-v", "--verbose", help="increase output verbosity", action="store_true")
parser.add_argument("-p", "--phenotype_file", help="phenotype file with variables continuos", type=str)
parser.add_argument("-o", "--output_file", help="output file", type=str)

args = parser.parse_args()
pheno = args.phenotype_file
pheno = Path(pheno).resolve()
name_pheno = PurePosixPath(pheno).stem
dir_pheno = PurePosixPath(pheno).parent

def save_multi_image(filename):
   pp = PdfPages(filename)
   fig_nums = plt.get_fignums()
   figs = [plt.figure(n) for n in fig_nums]
   for fig in figs:
      fig.savefig(pp, format='pdf')
   pp.close()

df = pd.read_csv(pheno, delimiter='\t', header=0)
print(df)

# show features with count of NaN values
s = df.isnull().sum()
s = s.sort_values(ascending=False)
s = s[s > 0]
s

# nombre des Nan par variable
print(f"NaN by variable in the phenotype file")
print(s)

df = df.dropna()
#print (df.head())
df.shape
#faire un control selon le nom de colonnes, le nb de colonnes, faire un recap de combien sont des nas

#### Pearson correlation
font1 = fm.FontProperties(size=20)
font2 = fm.FontProperties(size=24)
fig1 = plt.figure(figsize=(24, 24))
plt.title('Correlation Pearson des variables', y=1.05, size=18)
sns.heatmap(df.corr(), linewidths=0.3, vmax=1.0, square=True, cmap='coolwarm', linecolor='white', annot=True)
sns.pairplot(data=df)
plt.style.use('seaborn-darkgrid')

## PCA avec toutes les variables données par l'user en virant la premiere colonne
X = df.drop(['accession_id','group'], axis=1)
print(X.head())

# Z-score the feature # optional
modelStd = StandardScaler()
modelStd.fit(X)
x = modelStd.transform(X)

# on fit a partir de la matrice x des Zcores
pca = PCA()
model = pca.fit(x)

# explication de la variance dans c/axe
pca.explained_variance_ratio_.shape[0]

print("cumulated PCA variance ... ")
print(pca.explained_variance_ratio_.cumsum()*100)

fig2 = plt.figure(figsize=(24, 24))
#fig2 = plt.figure(figsize=(8,6))
plt.plot(pca.explained_variance_ratio_.cumsum())

n_components = sum(pca.explained_variance_ratio_.cumsum() < .95 ) + 1
print(f"plus de 95% de la variance est expliqué par {n_components} components")

# on plotte l'inertia dans c/axe
font1 = fm.FontProperties(size=12)
inertie = pd.DataFrame(pca.explained_variance_ratio_, columns=['Inertie'])
inertie['label'] = np.round(pca.explained_variance_ratio_.cumsum() * 100, 2)
inertie['Dimension'] = range(0, pca.explained_variance_ratio_.shape[0])
ndim = 8

#fig3 = plt.figure(figsize=(6, 4), dpi=120)
fig3 = plt.figure(figsize=(24, 24))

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
plt.style.use('seaborn-darkgrid')


## PCA avec n_components
modelPCA = PCA(n_components=n_components)
modelPCA.fit(x)
## transform of x (matrice de zscores)
dfPCA = pd.DataFrame(data=modelPCA.transform(x), columns=[f'Dim{str(x+1)}' for x in range(0, n_components)])

# on lui colle la colonne sp
dfPCA['accession_id'] = df['accession_id'].values
dfPCA['group'] = df['group'].values
print(dfPCA.head())

# plot de la correlation de pearson des variables de l'acp
#fig4 = plt.figure(figsize=(8,8))
fig4 = plt.figure(figsize=(24, 24))
sns.set(font_scale=2.5)
plt.title('Correlation Pearson des variables', y=1.05, size=18)
sns.heatmap(dfPCA.corr(),linewidths=0.3,vmax=1.0, fmt='.3f',
            square=True, cmap='coolwarm', linecolor='white', annot=True)
sns.set(font_scale=1)
plt.style.use('seaborn-darkgrid')

# PCA representation
sns.set(font_scale=2)
font1 = fm.FontProperties(size=16)
font2 = fm.FontProperties(size=32)

fig5 = plt.figure(figsize=(24, 24))
ax = sns.lmplot(x='Dim1',y='Dim2', hue='group', data=dfPCA,
                fit_reg=False, height=12, aspect=2 )
plt.title('PCA from phenotype file in KIsS ', fontproperties=font2)
plt.xlabel('Dimension 1', fontproperties=font1)
plt.ylabel('Dimension 2', fontproperties=font1)
def label_point(x, y, val, ax):
    a = pd.concat({'x': x, 'y': y, 'val': val}, axis=1)
    for i, point in a.iterrows():
        ax.text(point['x']+.02, point['y']+.02, str(point['val']),
                fontproperties=font1)

label_point(dfPCA.Dim1, dfPCA.Dim2, dfPCA.accession_id, plt.gca())

#plt.show()
#plt.style.use('seaborn-darkgrid')


### Pearson pour les variables dans les nouvelles dimensions de l'ACP
fig6 = plt.figure(figsize=(24, 24))
#fig6 = plt.figure(figsize=(52, 52))
#sns.set(font_scale=2.5)
plt.title("L'influence des variables dans les nouvelles dimensions", y=1.05, size=24)
sns.heatmap(pd.DataFrame(modelPCA.components_, columns=X.columns),
            fmt='.2f', linewidths=0.3, vmax=1.0,
            square=True, cmap='coolwarm', linecolor='white', annot=True);

#on va essayer de voir quelle sont les variables avec plus de poid dans c/dimension

save_multi_image("pcafromphenotype.pdf")
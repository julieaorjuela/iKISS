#!/usr/bin/env python
# coding: utf-8

import argparse
from pathlib import Path, PurePosixPath
import subprocess
import numpy as np               # linear algebra
import pandas as pd              # data processing, CSV file I/O (e.g. pd.read_csv)
import seaborn as sns            # Statistical Data Visualization
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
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

df = pd.read_csv(pheno, delimiter='\t', header=0)
df.head()

# show features with count of NaN values
s = climate.isnull().sum()
s = s.sort_values(ascending=False)
s = s[s > 0]
s

df = df.dropna()
df.shape
#faire un control selon le nom de colonnes, le nb de colonnes, faire un recap de combien sont des nas


font1 = fm.FontProperties(size=20)
font2 = fm.FontProperties(size=24)
plt.figure(figsize=(12,12))
plt.title('Correlation Pearson des variables', y=1.05, size=18)
sns.heatmap(df.corr(), linewidths=0.3, vmax=1.0,
            square=True, cmap='coolwarm', linecolor='white', annot=True)

sns.pairplot(data=df)


## PCA avec toutes les variables données par l'user
X = climate
y = species

x.shape






#!/usr/bin/env python
# coding: utf-8

from pandas_plink import read_plink1_bin
import argparse
from pathlib import Path, PurePath, PurePosixPath

parser = argparse.ArgumentParser()
parser.add_argument("-v", "--verbose", help="increase output verbosity", action="store_true")
parser.add_argument("-b", "--bed", help="give bed file", type=str)

args = parser.parse_args()
bed = args.bed

bed = Path(bed).resolve()
print(bed)

name = PurePosixPath(bed).stem
dir = PurePosixPath(bed).parent
bed = f"{dir}/{name}.bed"
fam = f"{dir}/{name}.fam"
bim = f"{dir}/{name}.bim"
fastq = f"{dir}/{name}.fastq"

print(f"bed: {bed}\nfam: {fam}\nbim: {bim}")

# read plink
G = read_plink1_bin(bed, bim, fam, verbose=True)

# Summary of the genotype values. The genotype values can be either 0, 1, 2, or math.nan
#G.values

# export kmers to fasta file before mapping
#shape = 1000
shape = G.variant.shape[0]
with open(fastq, 'w') as f:
    for i in range(0,shape):
        f.write(f">{i+1}\n")
        f.write(f"{G.snp[i].item()}\n")
        f.write(f"+\n")
        f.write(f"{'I' * len(G.snp[0].item())}\n")
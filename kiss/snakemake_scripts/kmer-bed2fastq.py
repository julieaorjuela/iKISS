#!/usr/bin/env python
# coding: utf-8
from pandas_plink import read_plink1_bin
import argparse
from pathlib import Path, PurePosixPath
import subprocess
from subprocess import PIPE
#import os

parser = argparse.ArgumentParser()
parser.add_argument("-v", "--verbose", help="increase output verbosity", action="store_true")
parser.add_argument("-b", "--bed", help="give bed file", type=str)

args = parser.parse_args()
bed = args.bed

bed = Path(bed).resolve()
#print(bed)

name = PurePosixPath(bed).stem
dir = PurePosixPath(bed).parent
bed = f"{dir}/{name}.bed"
fam = f"{dir}/{name}.fam"
bim = f"{dir}/{name}.bim"
fastq = f"{dir}/{name}.fastq"

# command = ["wc", "-l", f"{bim}"]
# #v>3.7 python shape = subprocess.run(command, capture_output=True, text=True).stdout.strip().split()[0]
# shape = subprocess.run(command, stdout=PIPE, stderr=PIPE)
# shape = int(str(shape.stdout).strip().split(' ')[0].split('\'')[1])
#
# #extract kmers directly from bim file
# with open(bim, 'r') as b, open(fastq, 'w') as f:
#     kmer = b.readline()
#     kmer = kmer.split('\t')[1]
#     for i in range(0, int(shape)):
#         print(f">{i+1}\n{kmer}\n+\n{'I' * len(kmer)}")
#         f.write(f">{i+1}\n{kmer}\n+\n{'I' * len(kmer)}\n")
#         #print(kmer, len(kmer))

# code using pandas_plink python package
# read plink
G = read_plink1_bin(bed, bim, fam, verbose=True)

# Summary of the genotype values. The genotype values can be either 0, 1, 2, or math.nan
#G.values

# export kmers to fasta file before mapping
#shape = 1000
shape = G.variant.shape[0]
with open(fastq, 'w') as f:
    for i in range(0, shape):
        f.write (f">{i+1}\n{G.snp[i].item()}\n+\n{'I' * len(G.snp[0].item())}\n")
#!/usr/bin/env python3
"""
sex_contigs.py merges the samtools coverage of the male and the female kmers mapped on the contigs
of the LFMM outliers, and gives every contig the z-score of its number of male and female kmers.
A contig of a sex specific region carries many kmers of one sex and few of the other.
Used for iKISS pipeline
"""
import argparse

import pandas as pd

parser = argparse.ArgumentParser(description='male and female kmers carried by each contig')
parser.add_argument('--male-coverage', required=True, help="samtools coverage of the male kmers vs the contigs")
parser.add_argument('--female-coverage', required=True, help="samtools coverage of the female kmers vs the contigs")
parser.add_argument('--output', required=True, help="kmers of each sex per contig (tsv)")
args = parser.parse_args()


def read_coverage(path, name):
    """number of kmers mapped on every contig, from samtools coverage"""
    coverage = pd.read_csv(path, sep='\t')
    coverage = coverage.rename(columns={"#rname": "contig", "endpos": "length", "numreads": name})
    return coverage[["contig", "length", name]]


contigs = read_coverage(args.male_coverage, "n_male_kmers").merge(
    read_coverage(args.female_coverage, "n_female_kmers"), on=["contig", "length"], how="outer")


def zscore(counts):
    # a run where every contig carries the same number of kmers has no outlier contig
    deviation = counts.std(ddof=0)
    return ((counts - counts.mean()) / deviation).round(3) if deviation else counts * 0.0


contigs["z_male"] = zscore(contigs["n_male_kmers"])
contigs["z_female"] = zscore(contigs["n_female_kmers"])
contigs = contigs.sort_values(["contig"], ignore_index=True)
contigs.to_csv(args.output, index=False, sep='\t')

print(f"{len(contigs)} contigs, {int(contigs['n_male_kmers'].sum())} male and "
      f"{int(contigs['n_female_kmers'].sum())} female kmers mapped")

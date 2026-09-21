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
parser.add_argument('--min-freq', type=float, default=0.7,
                    help="a contig is MALE when this share of its kmers are male kmers (FEMALE the other way round)")
parser.add_argument('--max-freq', type=float, default=0.3,
                    help="and when at most this share of them are female kmers")
args = parser.parse_args()


def read_coverage(path, name):
    """kmers mapped on every contig and the part of it they cover, from samtools coverage"""
    coverage = pd.read_csv(path, sep='\t')
    coverage = coverage.rename(columns={"#rname": "contig", "endpos": "length",
                                        "numreads": f"n_{name}_kmers", "coverage": f"coverage_{name}"})
    return coverage[["contig", "length", f"n_{name}_kmers", f"coverage_{name}"]]


contigs = read_coverage(args.male_coverage, "male").merge(
    read_coverage(args.female_coverage, "female"), on=["contig", "length"], how="outer")


def zscore(counts):
    # a run where every contig carries the same number of kmers has no outlier contig
    deviation = counts.std(ddof=0)
    return ((counts - counts.mean()) / deviation).round(3) if deviation else counts * 0.0


contigs["z_male"] = zscore(contigs["n_male_kmers"])
contigs["z_female"] = zscore(contigs["n_female_kmers"])


def tag(row):
    """MALE, FEMALE or NONE, from the share of the kmers of the contig that are male kmers.

    The same thresholds as the kmers themselves: a contig of a sex specific region carries the
    kmers of one sex and almost none of the other. A contig carrying no sex kmer at all is NONE."""
    total = row["n_male_kmers"] + row["n_female_kmers"]
    if total == 0:
        return "NONE"
    male_share = row["n_male_kmers"] / total
    if male_share >= args.min_freq:
        return "MALE"
    if male_share <= args.max_freq:
        return "FEMALE"
    return "NONE"


contigs["tag"] = contigs.apply(tag, axis=1) if len(contigs) else pd.Series(dtype=str)
contigs = contigs.sort_values(["contig"], ignore_index=True)
contigs.to_csv(args.output, index=False, sep='\t')

tagged = contigs["tag"].value_counts() if len(contigs) else {}
print(f"{len(contigs)} contigs, {int(contigs['n_male_kmers'].sum())} male and "
      f"{int(contigs['n_female_kmers'].sum())} female kmers mapped")
print(f"{tagged.get('MALE', 0)} contigs tagged MALE, {tagged.get('FEMALE', 0)} FEMALE "
      f"(at least {args.min_freq:.0%} of the kmers of one sex)")

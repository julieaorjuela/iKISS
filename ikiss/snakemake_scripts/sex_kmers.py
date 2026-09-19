#!/usr/bin/env python3
"""
sex_kmers.py reads the presence/absence pattern of the kmers associated with the sex (given by
filter_kmers) and classifies each of them: a MALE kmer is present in at least MIN_FREQ of the males
and in at most MAX_FREQ of the females, a FEMALE kmer is the other way round, the rest is NONE.
The frequencies are computed with the real number of samples of each sex.
Used for iKISS pipeline
"""
import argparse
import os

import numpy as np
import pandas as pd

parser = argparse.ArgumentParser(description='frequency of the sex kmers in each sex')
parser.add_argument('--table', required=True, help="presence/absence table written by filter_kmers")
parser.add_argument('--phenotype', required=True, help="phenotype file, the one given to LFMM")
parser.add_argument('--column', required=True, help="name of the sex column (PARAMS/SEX_DETECTION/COLUMN)")
parser.add_argument('--male', required=True, help="value of the column for the males")
parser.add_argument('--female', required=True, help="value of the column for the females")
parser.add_argument('--min-freq', type=float, default=0.7, help="minimum frequency in the carrying sex [default: %(default)s]")
parser.add_argument('--max-freq', type=float, default=0.3, help="maximum frequency in the other sex [default: %(default)s]")
parser.add_argument('--output', required=True, help="kmers with their frequencies and their class (tsv)")
parser.add_argument('--output-male-fasta', required=True, help="fasta of the MALE kmers")
parser.add_argument('--output-female-fasta', required=True, help="fasta of the FEMALE kmers")
args = parser.parse_args()

#### SAMPLES OF EACH SEX ####
# read as text: the sex can be coded with any pair of values
phenotype = pd.read_csv(args.phenotype, sep='\t', dtype=str)
if args.column not in phenotype.columns:
    raise ValueError(f"'{args.column}' is not a column of {args.phenotype}, found: {list(phenotype.columns)}")


def samples_of(value):
    samples = phenotype.loc[phenotype[args.column] == value, 'accession_id'].tolist()
    missing = [sample for sample in samples if sample not in table.columns]
    if missing:
        raise ValueError(f"samples of {args.phenotype} absent from {args.table}: {missing}")
    return samples


if os.path.getsize(args.table):
    table = pd.read_csv(args.table, sep='\t')
else:
    # LFMM found no kmer associated with the sex: the rest still writes its (empty) files
    table = pd.DataFrame(columns=["kmer"] + phenotype['accession_id'].tolist())
males = samples_of(args.male)
females = samples_of(args.female)
if not males or not females:
    raise ValueError(f"the column '{args.column}' of {args.phenotype} gives {len(males)} males "
                     f"('{args.male}') and {len(females)} females ('{args.female}')")

#### FREQUENCIES ####
kmers = pd.DataFrame({"sequence": table["kmer"]})
kmers["nM1"] = table[males].sum(axis=1).astype(int)
kmers["nM0"] = len(males) - kmers["nM1"]
kmers["nF1"] = table[females].sum(axis=1).astype(int)
kmers["nF0"] = len(females) - kmers["nF1"]
kmers["M1"] = (kmers["nM1"] / len(males)).round(4)
kmers["F1"] = (kmers["nF1"] / len(females)).round(4)

#### CLASSIFICATION ####
is_male = (kmers["M1"] >= args.min_freq) & (kmers["F1"] <= args.max_freq)
is_female = (kmers["F1"] >= args.min_freq) & (kmers["M1"] <= args.max_freq)
kmers["class"] = np.select([is_male, is_female], ["MALE", "FEMALE"], default="NONE")
kmers.to_csv(args.output, index=False, sep='\t')


def write_fasta(sequences, path):
    with open(path, "w") as fasta:
        for sequence in sequences:
            # the sequence is its own name: it is unique in the kmers table and it is what the
            # coverage of the contigs counts
            fasta.write(f">{sequence}\n{sequence}\n")


write_fasta(kmers.loc[is_male, "sequence"], args.output_male_fasta)
write_fasta(kmers.loc[is_female, "sequence"], args.output_female_fasta)

print(f"{len(kmers)} kmers associated with the sex, {int(is_male.sum())} MALE "
      f"(frequency >= {args.min_freq} in the {len(males)} males and <= {args.max_freq} in the "
      f"{len(females)} females), {int(is_female.sum())} FEMALE, "
      f"{int((~is_male & ~is_female).sum())} NONE")

#!/usr/bin/env python3
"""
sex_kmers.py reads the presence/absence pattern of the kmers associated with the sex (given by
filter_kmers) and classifies each of them: a MALE kmer is present in at least MIN_FREQ of the males
and in at most MAX_FREQ of the females, a FEMALE kmer is the other way round, the rest is NONE.
The frequencies are computed with the real number of samples of each sex, which means the samples
of SAMPLES_FILE -- the authority on what the run analyses -- whose sex is declared. The phenotype
file may cover more samples than the run, and a sample whose sex is not declared is left out of the
sex detection alone.
Used for iKISS pipeline
"""
import argparse
import os

import numpy as np
import pandas as pd

parser = argparse.ArgumentParser(description='frequency of the sex kmers in each sex')
parser.add_argument('--table', required=True, help="presence/absence table written by filter_kmers")
parser.add_argument('--phenotype', required=True, help="phenotype file, the one given to LFMM")
parser.add_argument('-s', '--samples', required=True, help="SAMPLES_FILE, the authority on the samples of the run (PARAMS/KMERS_MODULE/SAMPLES_FILE)")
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


# SAMPLES_FILE says what the run analyses, and the phenotype file may cover more samples than that:
# restrict it before anything is counted. The lists built below are used twice over -- as column
# selectors of the kmers table and as the denominators of the frequencies -- so a surplus sample
# would not only raise, it would skew every frequency.
declared = pd.read_csv(args.samples, sep='\t', dtype=str)
if 'accession_id' not in declared.columns:
    raise ValueError(f"'accession_id' is not a column of {args.samples}, found: {list(declared.columns)}")
analysed_samples = declared['accession_id'].tolist()
surplus = len(phenotype) - int(phenotype['accession_id'].isin(analysed_samples).sum())
if surplus:
    # the count and not the names: a master phenotype file can hold hundreds of them
    print(f"{surplus} line(s) of {args.phenotype} are not samples of {args.samples} and are left out")
phenotype = phenotype[phenotype['accession_id'].isin(analysed_samples)]


def samples_of(value):
    samples = phenotype.loc[phenotype[args.column] == value, 'accession_id'].tolist()
    # consistency check between the kmers table and SAMPLES_FILE, not a phenotype that is too wide:
    # the table is built from that same file (kmers_table_to_bed takes it as its --phentype_file),
    # so a sample of SAMPLES_FILE with no column of its own is an anomaly
    missing = [sample for sample in samples if sample not in table.columns]
    if missing:
        raise ValueError(f"samples of {args.samples} absent from the columns of {args.table}: {missing}")
    return samples


if os.path.getsize(args.table):
    table = pd.read_csv(args.table, sep='\t')
else:
    # LFMM found no kmer associated with the sex: the rest still writes its (empty) files. The
    # columns come from SAMPLES_FILE and not from the phenotype, which may be wider -- and this is
    # the path the DATATEST takes, so it is the one the test covers
    table = pd.DataFrame(columns=["kmer"] + analysed_samples)
males = samples_of(args.male)
females = samples_of(args.female)
if not males or not females:
    # module.py refuses this before the run starts; kept as a net for the script run by hand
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

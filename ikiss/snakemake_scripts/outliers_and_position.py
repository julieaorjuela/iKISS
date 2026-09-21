#!/usr/bin/env python3
"""
outliers_and_position.py gives every outlier kmer (detected by PCADAPT or LFMM) its position on
the reference, read from the BAM of the outlier mapping only. Unmapped outliers are kept in the
csv with mapped=False, so the stats can tell apart "not an outlier", "not mapped" and "filtered out".
Used for iKISS pipeline
"""
import argparse

import pandas as pd
import pysam

# secondary (0x100) and supplementary (0x800) alignments: one position per kmer
NOT_PRIMARY = 0x100 | 0x800

parser = argparse.ArgumentParser(description='position of the outlier kmers on the reference')
parser.add_argument('--outliers', required=True, help="merged_{method}_outliers.csv of merge_method.R")
parser.add_argument('--bam', required=True, help="sorted bam of the outlier mapping")
parser.add_argument('--bim', nargs='+', required=True, help="bim files of 3.TABLE2BED (one line per kmer)")
parser.add_argument('--mapping-stats', nargs='+', required=True, help="samtools stats of the per-bed bam (all kmers)")
parser.add_argument('--merge-flagstats', required=True, help="samtools flagstats -O tsv of the merged filtered bam")
parser.add_argument('--flag', type=int, default=4, help="samtools view -F equivalent [default: %(default)s]")
parser.add_argument('--qual', type=int, default=10, help="minimum MAPQ [default: %(default)s]")
parser.add_argument('--output', required=True, help="outliers with their position (tsv)")
parser.add_argument('--output-stats', required=True, help="counts of kmers and outliers (tsv metric/value)")
parser.add_argument('--output-by-chrom', required=True, help="outliers per reference sequence (tsv)")
args = parser.parse_args()


def count_lines(path):
    with open(path) as handle:
        return sum(1 for _ in handle)


def samtools_stats_value(path, field):
    """value of a 'SN  <field>:  <value>' line of samtools stats"""
    with open(path) as handle:
        for line in handle:
            if line.startswith("SN") and line.split("\t")[1] == f"{field}:":
                return int(line.split("\t")[2])
    raise ValueError(f"field '{field}' not found in {path}")


def flagstats_value(path, field):
    """value of a 'count  count_failed  <field>' line of samtools flagstats -O tsv"""
    with open(path) as handle:
        for line in handle:
            count, _, name = line.rstrip("\n").split("\t")
            if name == field:
                return int(count)
    raise ValueError(f"field '{field}' not found in {path}")


#### OUTLIERS ####
outliers = pd.read_csv(args.outliers, sep='\t', header="infer")
# merge_method.R writes the fasta with >{bedname}_{sequence}, which is the read name in the bam
outliers["read_name"] = outliers["bedname"].astype(str) + "_" + outliers["sequence"].astype(str)

#### POSITIONS FROM THE BAM ####
positions = []
with pysam.AlignmentFile(args.bam, "rb") as bam:
    references = dict(zip(bam.references, bam.lengths))
    for read in bam.fetch(until_eof=True):
        if read.flag & NOT_PRIMARY:
            continue
        mapped = not read.is_unmapped
        positions.append({
            "read_name": read.query_name,
            "mapped": mapped,
            # BED style: 0-based start, whatever the strand (reference_start is the leftmost position)
            "chrom": read.reference_name if mapped else pd.NA,
            "start": read.reference_start if mapped else pd.NA,
            "end": read.reference_end if mapped else pd.NA,
            "strand": ("-" if read.is_reverse else "+") if mapped else pd.NA,
            "mapq": read.mapping_quality if mapped else pd.NA,
            "pass_filters": bool(mapped and not (read.flag & args.flag) and read.mapping_quality >= args.qual),
        })
positions = pd.DataFrame(positions, columns=["read_name", "mapped", "chrom", "start", "end", "strand", "mapq", "pass_filters"])

outliers_with_position = outliers.merge(positions, on="read_name", how="left")
outliers_with_position["mapped"] = outliers_with_position["mapped"].fillna(False)
outliers_with_position["pass_filters"] = outliers_with_position["pass_filters"].fillna(False)
# nullable integers: unmapped outliers have no position, and a NA would turn the column into floats
for column in ("start", "end", "mapq"):
    outliers_with_position[column] = outliers_with_position[column].astype("Int64")
outliers_with_position.drop(columns=["read_name"]).to_csv(args.output, index=False, sep='\t')

#### STATS ####
kmers_total = sum(count_lines(bim) for bim in args.bim)
kmers_mapped = sum(samtools_stats_value(stats, "reads mapped") for stats in args.mapping_stats)
kmers_pass_filters = flagstats_value(args.merge_flagstats, "primary mapped")
outliers_total = len(outliers_with_position)
outliers_mapped = int(outliers_with_position["mapped"].sum())
outliers_pass_filters = int(outliers_with_position["pass_filters"].sum())


def percentage(part, total):
    return round(part * 100 / total, 3) if total else 0.0


# one line per metric, with its percentage next to it rather than on a line of its own.
# the percentage of a kmer line is a percentage of all the kmers, the one of an outlier line a
# percentage of all the outliers (except outliers_total, which is a percentage of the kmers)
stats = [
    ("kmers_total", kmers_total, ""),
    ("kmers_mapped", kmers_mapped, percentage(kmers_mapped, kmers_total)),
    ("kmers_pass_filters", kmers_pass_filters, percentage(kmers_pass_filters, kmers_total)),
    ("outliers_total", outliers_total, percentage(outliers_total, kmers_total)),
    ("outliers_mapped", outliers_mapped, percentage(outliers_mapped, outliers_total)),
    ("outliers_pass_filters", outliers_pass_filters, percentage(outliers_pass_filters, outliers_total)),
    ("filter_flag", args.flag, ""),
    ("filter_qual", args.qual, ""),
]
# values as strings: a single float in the column would print every count as 123.0
pd.DataFrame({"metric": [metric for metric, _, _ in stats],
              "value": [str(value) for _, value, _ in stats],
              "percentage": [str(pct) for _, _, pct in stats]}).to_csv(
    args.output_stats, index=False, sep='\t')

#### OUTLIERS BY REFERENCE SEQUENCE ####
kept = outliers_with_position[outliers_with_position["pass_filters"]]
by_chrom = pd.DataFrame({"chrom": list(references), "length": list(references.values())})
by_chrom["outliers_pass_filters"] = by_chrom["chrom"].map(kept["chrom"].value_counts()).fillna(0).astype(int)
by_chrom["outliers_per_Mb"] = (by_chrom["outliers_pass_filters"] * 1e6 / by_chrom["length"]).round(3)
by_chrom.sort_values("length", ascending=False).to_csv(args.output_by_chrom, index=False, sep='\t')

print(f"{outliers_total} outliers, {outliers_mapped} mapped, {outliers_pass_filters} passing "
      f"F{args.flag} Q{args.qual}, over {len(references)} reference sequences")

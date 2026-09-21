#!/usr/bin/env python3
"""
contigs_and_position.py gives every contig assembled from the outlier kmers its position on the
reference, read from the bam of the contig mapping, and the number of outlier kmers mergeTags put
in it. It is what the contig manhattan plot of the report is drawn from.
Used for iKISS pipeline
"""
import argparse

import pandas as pd
import pysam

# secondary (0x100) and supplementary (0x800) alignments: one position per contig
NOT_PRIMARY = 0x100 | 0x800

parser = argparse.ArgumentParser(description='position of the assembled contigs on the reference')
parser.add_argument('--contigs', required=True, help="outliers_{method}_mergetags.csv of mergeTags")
parser.add_argument('--bam', required=True, help="sorted bam of the contig mapping")
parser.add_argument('--flag', type=int, default=4, help="samtools view -F equivalent [default: %(default)s]")
parser.add_argument('--qual', type=int, default=10, help="minimum MAPQ [default: %(default)s]")
parser.add_argument('--output', required=True, help="contigs with their position (tsv)")
parser.add_argument('--output-by-chrom', required=True, help="length of the reference sequences (tsv)")
args = parser.parse_args()

#### CONTIGS ####
# mergeTags writes one line per contig: how many kmers it merged, the contig and the kmer the
# fasta header is built from. The header is >mergeTags_{length}_{sequence}
contigs = pd.read_csv(args.contigs, sep='\t')
for column in ("nb_merged_kmers", "sequence"):
    if column not in contigs.columns:
        raise ValueError(f"'{column}' is not a column of {args.contigs}, found: {list(contigs.columns)}")
contigs = contigs[["sequence", "nb_merged_kmers"]].drop_duplicates(subset="sequence")

#### POSITIONS FROM THE BAM ####
positions = []
with pysam.AlignmentFile(args.bam, "rb") as bam:
    references = dict(zip(bam.references, bam.lengths))
    for read in bam.fetch(until_eof=True):
        if read.flag & NOT_PRIMARY:
            continue
        mapped = not read.is_unmapped
        # mergeTags_{length}_{sequence}
        _, _, name = read.query_name.split("_", 2)
        positions.append({
            "contig": read.query_name,
            "sequence": name,
            "length": read.query_length,
            "mapped": mapped,
            "chrom": read.reference_name if mapped else pd.NA,
            "start": read.reference_start if mapped else pd.NA,
            "end": read.reference_end if mapped else pd.NA,
            "strand": ("-" if read.is_reverse else "+") if mapped else pd.NA,
            "mapq": read.mapping_quality if mapped else pd.NA,
            "pass_filters": bool(mapped and not (read.flag & args.flag) and read.mapping_quality >= args.qual),
        })
positions = pd.DataFrame(positions, columns=["contig", "sequence", "length", "mapped", "chrom",
                                             "start", "end", "strand", "mapq", "pass_filters"])

contigs_with_position = positions.merge(contigs, on="sequence", how="left")
# nullable integers: an unmapped contig has no position, and a NA would turn the column into floats
for column in ("start", "end", "mapq", "nb_merged_kmers"):
    contigs_with_position[column] = contigs_with_position[column].astype("Int64")
contigs_with_position.drop(columns=["sequence"]).to_csv(args.output, index=False, sep='\t')

#### REFERENCE SEQUENCES ####
kept = contigs_with_position[contigs_with_position["pass_filters"]]
by_chrom = pd.DataFrame({"chrom": list(references), "length": list(references.values())})
by_chrom["contigs_pass_filters"] = by_chrom["chrom"].map(kept["chrom"].value_counts()).fillna(0).astype(int)
by_chrom.sort_values("length", ascending=False).to_csv(args.output_by_chrom, index=False, sep='\t')

print(f"{len(contigs_with_position)} contigs, {int(contigs_with_position['mapped'].sum())} mapped, "
      f"{int(contigs_with_position['pass_filters'].sum())} passing F{args.flag} Q{args.qual}, "
      f"over {len(references)} reference sequences")

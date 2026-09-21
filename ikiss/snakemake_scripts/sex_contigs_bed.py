#!/usr/bin/env python3
"""
sex_contigs_bed.py writes, in BED, where the contigs tagged MALE or FEMALE align on the reference.
The tag is the last column, so bedtools intersect carries it next to the feature it falls in.
Used for iKISS pipeline
"""
import argparse

import pandas as pd
import pysam

parser = argparse.ArgumentParser(description='BED of the contigs carrying the kmers of one sex')
parser.add_argument('--bam', required=True, help="the contigs of the LFMM outliers mapped on the reference")
parser.add_argument('--sex', required=True, help="contigs_sex_kmers.tsv, with the tag of every contig")
parser.add_argument('--output', required=True, help="BED of the tagged contigs (bed)")
parser.add_argument('--tags', nargs='+', default=["MALE", "FEMALE"], help="the tags to keep")
parser.add_argument('--min-mapq', type=int, default=0,
                    help="alignments of a lower mapping quality are dropped: a contig placed "
                         "nowhere in particular should not be counted in a feature "
                         "(PARAMS/INTERSECT/FILTER_MAPQ_STATS)")
args = parser.parse_args()

contigs = pd.read_csv(args.sex, sep='\t')
if "tag" not in contigs.columns:
    raise ValueError(f"{args.sex} has no tag column, it was written by an older version of sex_contigs.py")
tags = dict(zip(contigs["contig"], contigs["tag"]))
wanted = set(args.tags)

lines = 0
ambiguous = 0
with pysam.AlignmentFile(args.bam, "rb") as bam, open(args.output, "w") as out:
    for alignment in bam:
        # one line per place a contig aligns: secondary and supplementary alignments are dropped,
        # they would count the same contig several times in the same feature
        if alignment.is_unmapped or alignment.flag & (0x100 | 0x800):
            continue
        if alignment.mapping_quality < args.min_mapq:
            ambiguous += 1
            continue
        tag = tags.get(alignment.query_name)
        if tag not in wanted:
            continue
        out.write("\t".join([
            alignment.reference_name,
            str(alignment.reference_start),
            str(alignment.reference_end),
            alignment.query_name,
            str(alignment.mapping_quality),
            "-" if alignment.is_reverse else "+",
            tag,
        ]) + "\n")
        lines += 1

kept = {tag: sum(1 for value in tags.values() if value == tag) for tag in sorted(wanted)}
print(f"{lines} alignments written for the contigs tagged " +
      ", ".join(f"{number} {tag}" for tag, number in kept.items()))
if ambiguous:
    print(f"{ambiguous} alignments dropped, their mapping quality is under {args.min_mapq}")

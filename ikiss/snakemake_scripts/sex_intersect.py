#!/usr/bin/env python3
"""
sex_intersect.py reads the intersection of the contigs tagged MALE or FEMALE with the features of
the annotation and counts how many features each sex hits, and how many contigs of each sex fall
in a feature.
Used for iKISS pipeline
"""
import argparse
import re

import pandas as pd

parser = argparse.ArgumentParser(description='features hit by the contigs of each sex')
parser.add_argument('--bed', required=True, help="bedtools intersect -wa -wb of the tagged contigs with the gff")
parser.add_argument('--sex', required=True, help="contigs_sex_kmers.tsv, with the tag of every contig")
parser.add_argument('--by-feature', required=True, help="one line per feature hit (tsv)")
parser.add_argument('--stats', required=True, help="how many contigs and features for each sex (tsv)")
args = parser.parse_args()

# the bed of sex_contigs_bed.py (7 columns) followed by the 9 columns of the gff
COLUMNS = ["sequence", "start", "stop", "contig", "mapq", "strand", "tag",
           "gff_sequence", "source", "feature", "feature_start", "feature_stop",
           "score", "feature_strand", "frame", "attributes"]


def attribute(attributes, keys):
    """the first of `keys` the attribute string holds, or an empty string"""
    for key in keys:
        found = re.search(rf"(?:^|;){key}=([^;]+)", str(attributes))
        if found:
            return found.group(1)
    return ""


def feature_name(attributes):
    """ID of the feature, or its Name, or the whole attribute string when it has neither"""
    return attribute(attributes, ("ID", "Name", "gene_id", "locus_tag")) or str(attributes)


def gene_name(attributes):
    """The gene the feature belongs to: an annotation on the transcripts (FEATURE = mRNA) gives
    one line per transcript of the same gene, and Parent is what ties them together. A feature
    that is already the gene has no Parent, and is its own gene."""
    return attribute(attributes, ("Parent", "gene_id", "locus_tag")) or feature_name(attributes)


contigs = pd.read_csv(args.sex, sep='\t')
tags = contigs["tag"] if "tag" in contigs.columns else pd.Series(dtype=str)

try:
    intersection = pd.read_csv(args.bed, sep='\t', header=None, names=COLUMNS)
except pd.errors.EmptyDataError:
    # no tagged contig, or none of them falls in a feature: the files are written empty
    intersection = pd.DataFrame(columns=COLUMNS)

columns = ["sequence", "gene", "gene_start", "gene_stop", "features", "male_contigs", "female_contigs", "contigs"]
if len(intersection):
    intersection["feature_id"] = intersection["attributes"].apply(feature_name)
    intersection["gene"] = intersection["attributes"].apply(gene_name)
    # one line per gene: the transcripts of a gene are the same locus, they would count it as
    # many times as it has transcripts. They stay in the `features` column, and in the bed.
    grouped = intersection.groupby(["sequence", "gene"])
    by_feature = grouped.agg(gene_start=("feature_start", "min"),
                             gene_stop=("feature_stop", "max"),
                             features=("feature_id", lambda ids: ",".join(sorted(set(ids)))),
                             contigs=("contig", "nunique"))
    by_tag = (intersection.groupby(["sequence", "gene", "tag"])["contig"]
              .nunique().unstack("tag", fill_value=0))
    by_feature = by_feature.join(by_tag).reset_index()
else:
    # without the two count columns: they are added below, from the tags, for both cases
    by_feature = pd.DataFrame(columns=[name for name in columns
                                       if name not in ("male_contigs", "female_contigs")])

for tag in ("MALE", "FEMALE"):
    if tag not in by_feature.columns:
        by_feature[tag] = 0
by_feature = by_feature.rename(columns={"MALE": "male_contigs", "FEMALE": "female_contigs"})
by_feature = by_feature.reindex(columns=columns)
by_feature = by_feature.sort_values(["contigs", "gene"], ascending=[False, True], ignore_index=True)
by_feature.to_csv(args.by_feature, index=False, sep='\t')

rows = []
for tag in ("MALE", "FEMALE"):
    tagged = int((tags == tag).sum())
    part = intersection[intersection["tag"] == tag] if len(intersection) else intersection
    in_feature = part["contig"].nunique()
    rows.append({
        "tag": tag,
        "contigs": tagged,
        "contigs_in_a_feature": in_feature,
        "percentage": f"{in_feature / tagged:.1%}" if tagged else "",
        # the genes, and the features of the annotation they were found through: with
        # FEATURE = mRNA a gene is hit once per transcript
        "genes_hit": part["gene"].nunique() if len(part) else 0,
        "features_hit": part["feature_id"].nunique() if len(part) else 0,
    })
stats = pd.DataFrame(rows)
stats.to_csv(args.stats, index=False, sep='\t')

print(stats.to_string(index=False))
print(f"{len(by_feature)} genes hit by the tagged contigs")

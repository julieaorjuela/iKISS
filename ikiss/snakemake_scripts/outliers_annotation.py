#!/usr/bin/env python3
"""
outliers_annotation.py puts in one table everything the workflow knows about an outlier kmer: its
p-values by dimension, where it maps on the reference, and the genes it falls in.

It is the twin of contigs_annotation.py, one line per kmer instead of one per contig, and it reads
the genes the same way: over PARAMS/INTERSECT/FILTER_MAPQ_STATS, so this table and the per-gene
statistics written next to it count the same ones.
Used for iKISS pipeline
"""
import argparse
from pathlib import Path

import pandas as pd

# the two scripts live in the same directory, which python puts on sys.path for the one it runs
from contigs_annotation import read_genes


def read_outliers(positions_file):
    """one line per outlier kmer: its p-values, its group and its position on the reference"""
    table = pd.read_csv(positions_file, sep='\t')
    for column in ("sequence", "bedname"):
        if column not in table.columns:
            raise ValueError(f"'{column}' is not a column of {positions_file}, found: "
                             f"{list(table.columns)}")
    # the fasta of merge_method, and so the bam and the bed of the intersect, names a kmer
    # {bedname}_{sequence}. The name is rebuilt from the csv and never split out of the bed: a
    # bedname holds underscores itself, so a split would be ambiguous
    table.insert(0, "kmer", table["bedname"] + "_" + table["sequence"])
    return table


def read_sex_kmers(sex_file):
    """what the sex detection says of every kmer: the share of each sex carrying it, and its class

    `M1` and `F1` of `sex_kmers.tsv` are those shares; the raw counts stay in that file, being
    derivable from them. A run where LFMM finds no kmer for the sex column writes a file with its
    header only, which merges into empty columns.
    """
    if not sex_file or not Path(sex_file).exists():
        return pd.DataFrame(columns=["sequence"])
    sex = pd.read_csv(sex_file, sep='\t')
    wanted = [column for column in ("sequence", "M1", "F1", "class") if column in sex.columns]
    return sex[wanted].rename(columns={"M1": "males_carrying", "F1": "females_carrying",
                                       "class": "sex_class"})


def merge(outliers, genes, sex=None):
    """everything known about an outlier kmer, one line each"""
    table = outliers.merge(genes.rename(columns={"contig": "kmer"}), on="kmer", how="left")
    if sex is not None and len(sex.columns) > 1:
        table = table.merge(sex, on="sequence", how="left")
    for column in ("genes", "gene_notes", "sex_class"):
        if column in table.columns:
            table[column] = table[column].fillna("")
    return table


def summarise(table, with_genes=True):
    """what the table says, in the numbers the report shows

    A line whose source did not run is left out, never written as a zero: an absence of measure
    and a measure of zero read the same way in a table and mean the opposite.
    """
    rows = [{"outlier kmers": "found by the method", "number": len(table)}]
    if "mapped" in table.columns:
        rows.append({"outlier kmers": "mapped on the reference",
                     "number": int(table["mapped"].sum())})
    # `mapped` only means "not unmapped": a kmer of a repeated region is placed with a mapping
    # quality of 0, that is to say anywhere
    if "pass_filters" in table.columns:
        rows.append({"outlier kmers": "placed over the mapping filters",
                     "number": int(table["pass_filters"].sum())})
    if with_genes:
        has_gene = table["genes"].astype(bool) if "genes" in table.columns else pd.Series(
            False, index=table.index)
        rows.append({"outlier kmers": "in a gene of the annotation",
                     "number": int(has_gene.sum())})
    if "sex_class" in table.columns:
        for sex in ("MALE", "FEMALE"):
            rows.append({"outlier kmers": f"classified {sex}",
                         "number": int((table["sex_class"] == sex).sum())})
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="everything known about every outlier kmer, in "
                                                 "one table")
    parser.add_argument('-p', '--positions', required=True,
                        help="outliers_with_position.csv of 10.OUTLIERS_{method}_POSITION")
    parser.add_argument('-i', '--intersect', default=None,
                        help="the bed of bedtools intersect, when INTERSECT ran")
    parser.add_argument('--sex', default=None,
                        help="sex_kmers.tsv of 17.SEX_DETECTION, when SEX_DETECTION ran "
                             "(LFMM only)")
    parser.add_argument('-m', '--mapq', type=int, default=None,
                        help="keep the alignments of that bed over this mapping quality, as "
                             "stats_intersect.py does (PARAMS/INTERSECT/FILTER_MAPQ_STATS)")
    parser.add_argument('-o', '--output', required=True, help="the merged table (tsv)")
    parser.add_argument('--summary', default=None, help="where the counts are written (tsv)")
    args = parser.parse_args()

    outliers = read_outliers(args.positions)
    genes = read_genes(args.intersect, args.mapq)
    if args.intersect and len(genes) and not genes["contig"].isin(set(outliers["kmer"])).any():
        # the names are built the same way on both sides, so an empty intersection is a naming
        # change somewhere, not a result
        raise ValueError(f"none of the kmers of {args.intersect} is named like the kmers of "
                         f"{args.positions} (for instance {genes['contig'].iloc[0]!r} against "
                         f"{outliers['kmer'].iloc[0]!r}): the merge would be empty")

    table = merge(outliers, genes, read_sex_kmers(args.sex))
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output, sep='\t', index=False)

    counts = summarise(table, with_genes=bool(args.intersect))
    if args.summary:
        counts.to_csv(args.summary, sep='\t', index=False)
    print(counts.to_string(index=False))


if __name__ == '__main__':
    main()

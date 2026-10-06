#!/usr/bin/env python3
"""
contigs_annotation.py puts in one table everything the workflow knows about a contig assembled
from the outliers: its length and the outlier kmers it merges, where it maps on the reference, the
genes it falls in, and what diamond blastx found it looks like.

The point of the table is the last column against the one before: a contig that falls in an
annotated gene already has a function, the interesting ones are those that map nowhere, or in no
gene, and that diamond still recognises.
Used for iKISS pipeline
"""
import argparse
import re
from pathlib import Path

import pandas as pd

# the columns diamond writes with --outfmt 6 qseqid sseqid pident length evalue bitscore stitle
DIAMOND_COLUMNS = ("contig", "hit", "identity_percent", "alignment_length", "evalue", "bitscore",
                   "hit_description")


def read_contigs(mergetags_csv, positions_file=None):
    """one line per contig: its length and the outlier kmers mergeTags merged into it

    `contigs_with_position.tsv` holds that and the mapping, so it is preferred when the contigs
    were mapped; without it the table is built from the csv of mergeTags.
    """
    if positions_file and Path(positions_file).exists():
        return pd.read_csv(positions_file, sep='\t')
    contigs = pd.read_csv(mergetags_csv, sep='\t')
    # mergeTags names a contig after its length and its first kmer, as in the fasta it writes
    return pd.DataFrame({
        "contig": [f"mergeTags_{len(sequence)}_{sequence[:31]}" for sequence in contigs["contig"]],
        "length": contigs["contig"].str.len(),
        "nb_merged_kmers": contigs["nb_merged_kmers"],
    })


def read_genes(intersect_bed):
    """the genes every contig falls in, from the bed bedtools wrote

    The contig is the 4th column, the attributes of the GFF are the last one: `ID=` names the
    gene and `Note=`, when the annotation has one, already describes what it does.
    """
    if not intersect_bed or not Path(intersect_bed).exists():
        return pd.DataFrame(columns=["contig", "genes", "gene_notes"])
    rows = []
    with open(intersect_bed) as handle:
        for line in handle:
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 5:
                continue
            attributes = fields[-1]
            gene = re.search(r"ID=([^;]+)", attributes)
            note = re.search(r"Note=([^;]+)", attributes)
            rows.append({"contig": fields[3],
                         "gene": gene.group(1) if gene else "",
                         "note": note.group(1) if note else ""})
    if not rows:
        return pd.DataFrame(columns=["contig", "genes", "gene_notes"])
    hits = pd.DataFrame(rows)
    # a contig long enough to cross two genes has a line per gene: they are joined, in order
    grouped = hits.groupby("contig").agg(
        genes=("gene", lambda names: ";".join(dict.fromkeys(name for name in names if name))),
        gene_notes=("note", lambda notes: ";".join(dict.fromkeys(note for note in notes if note))))
    return grouped.reset_index()


def read_hits(diamond_file):
    """the best diamond hit of every contig: the one with the highest bitscore"""
    if not diamond_file or not Path(diamond_file).exists():
        return pd.DataFrame(columns=list(DIAMOND_COLUMNS))
    hits = pd.read_csv(diamond_file, sep='\t', names=list(DIAMOND_COLUMNS))
    if hits.empty:
        return hits
    # diamond already sorts its hits by bitscore, but a sort makes the choice explicit
    best = hits.sort_values("bitscore", ascending=False).groupby("contig", as_index=False).first()
    return best


def merge(contigs, genes, hits):
    """everything known about a contig, one line each"""
    table = contigs.merge(genes, on="contig", how="left").merge(hits, on="contig", how="left")
    for column in ("genes", "gene_notes", "hit", "hit_description"):
        if column in table.columns:
            table[column] = table[column].fillna("")
    return table.sort_values("nb_merged_kmers", ascending=False)


def summarise(table, searched):
    """what the table says, in the numbers the report shows"""
    has_gene = table["genes"].astype(bool) if "genes" in table.columns else pd.Series(False, index=table.index)
    has_hit = table["hit"].astype(bool) if "hit" in table.columns else pd.Series(False, index=table.index)
    mapped = table["mapped"] if "mapped" in table.columns else pd.Series(False, index=table.index)
    return pd.DataFrame([
        {"contigs": "assembled from the outliers", "number": len(table)},
        {"contigs": "searched with diamond", "number": int(searched)},
        {"contigs": "mapped on the reference", "number": int(mapped.sum())},
        {"contigs": "in a gene of the annotation", "number": int(has_gene.sum())},
        {"contigs": "recognised by diamond", "number": int(has_hit.sum())},
        # the ones the module is there for: no gene to name them, and diamond still knows them
        {"contigs": "recognised by diamond only", "number": int((has_hit & ~has_gene).sum())},
    ])


def main():
    parser = argparse.ArgumentParser(description="everything known about every assembled contig, "
                                                 "in one table")
    parser.add_argument('-c', '--contigs', required=True,
                        help="outliers_{method}_mergetags.csv of 11.ASSEMBLY_OUTLIERS_{method}")
    parser.add_argument('-p', '--positions', default=None,
                        help="contigs_with_position.tsv, when the contigs were mapped")
    parser.add_argument('-i', '--intersect', default=None,
                        help="the bed of bedtools intersect, when INTERSECT ran")
    parser.add_argument('-d', '--diamond', default=None,
                        help="the hits of diamond blastx (outfmt 6)")
    parser.add_argument('-s', '--searched', type=int, default=0,
                        help="how many contigs were long enough to be searched")
    parser.add_argument('-o', '--output', required=True, help="the merged table (tsv)")
    parser.add_argument('--summary', default=None, help="where the counts are written (tsv)")
    args = parser.parse_args()

    table = merge(read_contigs(args.contigs, args.positions),
                  read_genes(args.intersect),
                  read_hits(args.diamond))
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output, sep='\t', index=False)

    counts = summarise(table, args.searched)
    if args.summary:
        counts.to_csv(args.summary, sep='\t', index=False)
    print(counts.to_string(index=False))


if __name__ == '__main__':
    main()

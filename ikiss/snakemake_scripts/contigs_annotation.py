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
    for column in ("nb_merged_kmers", "contig", "sequence"):
        if column not in contigs.columns:
            raise ValueError(f"'{column}' is not a column of {mergetags_csv}, found: "
                             f"{list(contigs.columns)}")
    # mergeTags writes a line per contig and per dimension, so a contig appears several times
    contigs = contigs.drop_duplicates(subset="sequence")
    # the fasta header is >mergeTags_{length}_{sequence}: the length of the assembled contig and
    # the kmer of the `sequence` column, which is not the beginning of the contig
    lengths = contigs["contig"].str.len()
    return pd.DataFrame({
        "contig": "mergeTags_" + lengths.astype(str) + "_" + contigs["sequence"],
        "length": lengths,
        "nb_merged_kmers": contigs["nb_merged_kmers"],
    })


def read_searched(fasta):
    """the names of the contigs diamond searched, read from the fasta it was given

    That fasta is the one `mergetags` filtered at FILTER_CONTIG_SIZE, while the csv next to it
    holds every contig the assembly wrote: on real data the two differ by an order of magnitude,
    so the table is restricted to these names and every count is measured on one population.
    """
    names = []
    with open(fasta) as handle:
        for line in handle:
            if line.startswith('>'):
                names.append(line[1:].split()[0])
    return names


def read_genes(intersect_bed, mapq=None):
    """the genes every contig falls in, from the bed bedtools wrote

    The contig is the 4th column, its mapping quality the 5th, the attributes of the GFF the last
    one: `ID=` names the gene and `Note=`, when the annotation has one, already describes what it
    does.

    `bedtools intersect` is given the bam unfiltered, so a contig of a repeated region is placed
    with a mapping quality of 0, that is to say anywhere, and the gene it then falls in is no
    evidence. The alignments are kept over `mapq` exactly as `stats_intersect.py` does it, with
    the same `PARAMS/INTERSECT/FILTER_MAPQ_STATS` and the same strict comparison, so this table
    and the stats of `14.ANNOTATION` count the same genes.
    """
    if not intersect_bed or not Path(intersect_bed).exists():
        return pd.DataFrame(columns=["contig", "genes", "gene_notes"])
    rows = []
    with open(intersect_bed) as handle:
        for line in handle:
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 5:
                continue
            if mapq is not None:
                try:
                    if float(fields[4]) <= mapq:
                        continue
                except ValueError:
                    # the header bedtools writes with -header, and anything else without a number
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


def read_sex(sex_file):
    """what the sex detection says of every contig: its male and female kmers, and its tag

    `length` is left out, the merged table holding it already. A run where LFMM finds no kmer for
    the sex column writes a file with its header only, which merges into empty columns.
    """
    if not sex_file or not Path(sex_file).exists():
        return pd.DataFrame(columns=["contig"])
    sex = pd.read_csv(sex_file, sep='\t')
    wanted = [column for column in ("contig", "n_male_kmers", "coverage_male", "n_female_kmers",
                                    "coverage_female", "z_male", "z_female", "tag")
              if column in sex.columns]
    return sex[wanted].rename(columns={"tag": "sex_tag"})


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


def merge(contigs, genes, hits, sex=None):
    """everything known about a contig, one line each"""
    table = contigs.merge(genes, on="contig", how="left").merge(hits, on="contig", how="left")
    if sex is not None and len(sex.columns) > 1:
        table = table.merge(sex, on="contig", how="left")
    for column in ("genes", "gene_notes", "hit", "hit_description", "sex_tag"):
        if column in table.columns:
            table[column] = table[column].fillna("")
    return table.sort_values("nb_merged_kmers", ascending=False)


def summarise(table, assembled, with_genes=True, with_diamond=True):
    """what the table says, in the numbers the report shows

    Every line but the first counts the contigs **of the table**, that is the ones diamond
    searched. `assembled` is only there to say how many the assembly wrote before the filter.

    A line whose source did not run is left out, never written as a zero: an absence of measure
    and a measure of zero read the same way in a table and mean the opposite.
    """
    has_gene = table["genes"].astype(bool) if "genes" in table.columns else pd.Series(False, index=table.index)
    has_hit = table["hit"].astype(bool) if "hit" in table.columns else pd.Series(False, index=table.index)
    rows = [
        {"contigs": "assembled from the outliers", "number": int(assembled)},
        # the population of the table: the contigs of the filtered fasta, which are the ones
        # diamond searched when it ran
        {"contigs": "searched with diamond" if with_diamond else "kept by the assembly filter",
         "number": len(table)},
    ]
    # without MAPPING_CONTIGS nothing was mapped: the lines are left out rather than written as
    # zeros, which read as a result instead of as an absence of measure
    if "mapped" in table.columns:
        rows.append({"contigs": "mapped on the reference", "number": int(table["mapped"].sum())})
    # `mapped` only means "not unmapped": a contig of a repeated region is placed with a mapq of 0,
    # that is to say anywhere. `pass_filters` is the alignment that holds, and `bedtools intersect`
    # reads the bam without filtering it, so a gene found under a mapq 0 is no evidence either
    reliable = table["pass_filters"] if "pass_filters" in table.columns else None
    if reliable is not None:
        rows.append({"contigs": "placed over the mapping filters", "number": int(reliable.sum())})
    # the genes are already read over FILTER_MAPQ_STATS, so this line needs no second reading
    if with_genes:
        rows.append({"contigs": "in a gene of the annotation", "number": int(has_gene.sum())})
    if "sex_tag" in table.columns:
        tagged = table["sex_tag"].isin(("MALE", "FEMALE"))
        rows.append({"contigs": "tagged MALE or FEMALE", "number": int(tagged.sum())})
    if with_diamond:
        rows.append({"contigs": "recognised by diamond", "number": int(has_hit.sum())})
        if with_genes:
            # the line the module is there for: no gene to name them, and diamond still knows
            # them. Neither of the two needs an alignment on the reference, which is what makes
            # them the solid ones
            rows.append({"contigs": "recognised by diamond only",
                         "number": int((has_hit & ~has_gene).sum())})
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="everything known about every assembled contig, "
                                                 "in one table")
    parser.add_argument('-c', '--contigs', required=True,
                        help="outliers_{method}_mergetags.csv of 11.ASSEMBLY_OUTLIERS_{method}")
    parser.add_argument('-p', '--positions', default=None,
                        help="contigs_with_position.tsv, when the contigs were mapped")
    parser.add_argument('-i', '--intersect', default=None,
                        help="the bed of bedtools intersect, when INTERSECT ran")
    parser.add_argument('--sex', default=None,
                        help="contigs_sex_kmers.tsv of 17.SEX_DETECTION, when SEX_DETECTION ran "
                             "(LFMM only)")
    parser.add_argument('-m', '--mapq', type=int, default=None,
                        help="keep the alignments of that bed over this mapping quality, as "
                             "stats_intersect.py does (PARAMS/INTERSECT/FILTER_MAPQ_STATS)")
    parser.add_argument('-d', '--diamond', default=None,
                        help="the hits of diamond blastx (outfmt 6)")
    parser.add_argument('-s', '--searched', required=True,
                        help="the fasta given to diamond, outliers_{method}_mergetags.fasta of "
                             "the assembly: the table is restricted to the contigs it holds")
    parser.add_argument('-o', '--output', required=True, help="the merged table (tsv)")
    parser.add_argument('--summary', default=None, help="where the counts are written (tsv)")
    args = parser.parse_args()

    contigs = read_contigs(args.contigs, args.positions)
    # always from the csv: with the positions file `contigs` already holds the filtered set, and
    # the first line of the summary is how many contigs the assembly wrote before the filter
    assembled = pd.read_csv(args.contigs, sep='\t', usecols=["sequence"]).nunique().iloc[0]
    searched = set(read_searched(args.searched))
    kept = contigs[contigs["contig"].isin(searched)]
    if searched and contigs.shape[0] and kept.empty:
        # the names of the fasta and the ones of the table are built the same way, so an empty
        # intersection is a naming change somewhere, not a result: say so instead of writing an
        # empty table
        raise ValueError(f"none of the {len(searched)} contigs of {args.searched} is named like "
                         f"the contigs of the table (for instance "
                         f"{contigs['contig'].iloc[0]!r} against "
                         f"{next(iter(searched))!r}): the merge would be empty")
    contigs = kept

    table = merge(contigs, read_genes(args.intersect, args.mapq), read_hits(args.diamond),
                  read_sex(args.sex))
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output, sep='\t', index=False)

    counts = summarise(table, assembled, with_genes=bool(args.intersect),
                       with_diamond=bool(args.diamond))
    if args.summary:
        counts.to_csv(args.summary, sep='\t', index=False)
    print(counts.to_string(index=False))


if __name__ == '__main__':
    main()

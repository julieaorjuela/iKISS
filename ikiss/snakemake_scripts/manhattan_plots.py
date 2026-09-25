#!/usr/bin/env python3
"""
manhattan_plots.py draws the position of the outlier kmers (or of the contigs assembled from them)
along the sequences of the reference, one plot per phenotype of LFMM or per component of PCADAPT.

It reads what outliers_and_position.py and contigs_and_position.py wrote: the positions of the
kmers, and the lengths of the sequences of the reference taken from the bam header. The pages of
the report and the manipulation page of REPORT/MANIPULATION both import it, so the report and what
the user renders again draw exactly the same thing.
Used for iKISS pipeline
"""
import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

# columns of outliers_with_position.csv that are not a p-value
METADATA_COLUMNS = ("sequence", "bedname", "segment_nb", "kmer_number", "PC",
                    "mapped", "chrom", "start", "end", "strand", "mapq", "pass_filters")
DEFAULT_COLOURS = ("#1f4e79", "#e07b39")


def pvalue_columns(outliers):
    """p-value columns to plot: the phenotypes for LFMM, the global and the componentwise
    p-values for PCADAPT."""
    return [column for column in outliers.columns if column not in METADATA_COLUMNS]


def natural_key(name):
    """chr2 before chr10"""
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", str(name))]


def chromosomes_to_plot(by_chrom_file, plot_chromosomes=(), max_contigs=100):
    """sequences of the reference to draw, their lengths and the notes to show in the report"""
    # written by outliers_and_position.py from the bam header, longest sequence first
    sequences = pd.read_csv(by_chrom_file, sep="\t")
    notes = []
    selected = []
    if plot_chromosomes:
        known = set(sequences["chrom"].astype(str))
        selected = [name for name in plot_chromosomes if name in known]
        missing = [name for name in plot_chromosomes if name not in known]
        if missing:
            notes.append(f"{len(missing)} name(s) of `PLOT_CHROMOSOMES` are absent from the "
                         f"reference and were ignored: {', '.join(missing)}.")
        if not selected:
            notes.append("None of the `PLOT_CHROMOSOMES` names was found in the reference, "
                         "the whole reference is drawn instead.")
    if not selected:
        if len(sequences) <= max_contigs:
            selected = sorted(sequences["chrom"].astype(str), key=natural_key)
        else:
            # the bam header order is the order of the reference, keep the longest sequences
            selected = sorted(sequences["chrom"].astype(str).head(max_contigs), key=natural_key)
            notes.append(f"The reference has {len(sequences)} sequences: only the {max_contigs} "
                         f"longest are drawn. Use `PARAMS/MAPPING_KMERS/PLOT_CHROMOSOMES` to "
                         f"choose the sequences yourself.")
    lengths = sequences.set_index(sequences["chrom"].astype(str))["length"]
    return selected, lengths, notes


def manhattan(points, column, selected, lengths, title, ylabel=None, log_scale=True,
              figure_size=(11, 3.2), point_size=4, colours=DEFAULT_COLOURS, save=None):
    """one manhattan plot of `column` along the selected sequences: -log10 of the pvalues of the
    outlier kmers, or the value itself for the contigs

    The figure is shown (a notebook) or written to `save` (the CLI).
    """
    data = points.loc[points[column].notna(), ["chrom", "start", column]].copy()
    if data.empty:
        print(f"nothing to draw for {column}")
        return
    offsets = {}
    ticks = {}
    origin = 0
    for chrom in selected:
        offsets[chrom] = origin
        ticks[chrom] = origin + lengths[chrom] / 2
        origin += lengths[chrom]
    data["x"] = data["start"] + data["chrom"].map(offsets)
    # a p-value of 0 (underflow of the test) would give an infinite -log10
    data["y"] = -np.log10(data[column].clip(lower=np.finfo(float).tiny)) if log_scale else data[column]

    figure, axes = plt.subplots(figsize=figure_size)
    for rank, chrom in enumerate(selected):
        drawn = data[data["chrom"] == chrom]
        if drawn.empty:
            continue
        axes.scatter(drawn["x"], drawn["y"], s=point_size, linewidths=0,
                     color=colours[rank % len(colours)], rasterized=True)
    axes.set_xlim(0, origin)
    axes.set_xticks([ticks[chrom] for chrom in selected])
    axes.set_xticklabels(selected, rotation=90 if len(selected) > 1 else 0,
                         fontsize=6 if len(selected) > 20 else 8)
    axes.set_xlabel("position on the reference")
    axes.set_ylabel(ylabel or "-log10(p-value)")
    axes.set_title(title)
    axes.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    if save:
        plt.savefig(save, dpi=200)
        plt.close(figure)
    else:
        plt.show()


def main():
    parser = argparse.ArgumentParser(description="manhattan plots of the outlier kmers or of the "
                                                 "contigs assembled from them")
    parser.add_argument('-p', '--positions', required=True,
                        help="outliers_with_position.csv, or contigs_with_position.tsv")
    parser.add_argument('-c', '--by-chrom', required=True,
                        help="the *_by_chrom.tsv written next to it, with the length of every "
                             "sequence of the reference")
    parser.add_argument('-o', '--output', required=True, help="directory of the png")
    parser.add_argument('--column', action='append', default=None,
                        help="column to draw, repeatable (default: every p-value column, or "
                             "nb_merged_kmers for the contigs)")
    parser.add_argument('--max-columns', type=int, default=0,
                        help="draw only the first N columns (0: all of them)")
    parser.add_argument('--chromosome', action='append', default=[],
                        help="sequence of the reference to draw, repeatable "
                             "(PARAMS/MAPPING_KMERS/PLOT_CHROMOSOMES)")
    parser.add_argument('--max-contigs', type=int, default=100,
                        help="how many sequences are drawn at most when none is named "
                             "[default: %(default)s]")
    parser.add_argument('--title', default="", help="what to write in front of the column name")
    args = parser.parse_args()

    matplotlib.use("Agg")
    points = pd.read_csv(args.positions, sep="\t")
    selected, lengths, notes = chromosomes_to_plot(args.by_chrom, args.chromosome, args.max_contigs)
    for note in notes:
        print(note)

    contigs = "nb_merged_kmers" in points.columns
    columns = args.column or (["nb_merged_kmers"] if contigs else pvalue_columns(points))
    if args.max_columns:
        columns = columns[:args.max_columns]
    drawn = points[points["pass_filters"] & points["chrom"].astype(str).isin(selected)]
    print(f"{len(drawn)} of the {len(points)} lines are drawn, on {len(selected)} sequence(s)")

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    for column in columns:
        name = re.sub(r"[^A-Za-z0-9_.-]", "_", column)
        manhattan(drawn, column, selected, lengths, f"{args.title} {column}".strip(),
                  ylabel="outlier kmers in the contig" if contigs else None,
                  log_scale=not contigs, save=output / f"manhattan_{name}.png")
        print(f"{output}/manhattan_{name}.png")


if __name__ == '__main__':
    main()

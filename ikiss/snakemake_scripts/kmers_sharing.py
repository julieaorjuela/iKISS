#!/usr/bin/env python3
"""
kmers_sharing.py says how the kmers of a run are shared between the samples: how many are in every
sample (core), in most of them (soft-core), in some (shell) or in a single one (cloud), and how the
pangenome would grow with more samples.

Everything is read from files the workflow already wrote: the sharing histogram
`kmers_to_use.shareness` of list_kmers_found_in_multiple_samples, the kmers it rejected
(`kmers_to_use.no_pass_kmers`) and the counts in the logs of kmers_gwas_per_sample. Nothing is
recomputed from the kmers themselves.
Used for iKISS pipeline
"""
import argparse
from pathlib import Path, PurePosixPath

import pandas as pd

# the counts of kmers_add_strand_information, read in its log by their label, never by their
# order: a log where a line appears twice used to shift every column
LABELS = {"Canonized kmers": "Canonized",
          "Non-canon kmers": "Non-canonized",
          "Non-canon kmers found": "Non-canonized_found",
          "kmers to save": "kmers_saved"}


def read_sample_counts(logs):
    """the kmers of every sample, from the logs of kmers_gwas_per_sample

    A sample whose log holds no count is a line of the table with no number in it, never a sample
    missing from the result.
    """
    data = {}
    for log in logs:
        name = PurePosixPath(Path(log).resolve()).stem.split('_KMERS_MODULE')[0]
        counts = {}
        with open(log, 'r') as lines:
            for line in lines:
                label, separator, value = line.partition(":")
                value = value.strip().split("\t")[-1].strip()
                # the last line carrying a label wins: it is the summary of the whole sample
                if separator and label.strip() in LABELS and value.isdigit():
                    counts[LABELS[label.strip()]] = int(value)
        data[name] = counts
    table = pd.DataFrame.from_dict(data, orient='index')
    return table.reindex(index=sorted(data), columns=list(LABELS.values())).rename_axis("sample")


def read_shareness(path):
    """the sharing histogram: how many kmers are carried by 1, 2 ... N samples"""
    table = pd.read_csv(path, sep='\t')
    table.columns = ["samples_carrying", "kmers"]
    return table


def read_no_pass(path):
    """how many times the kmers rejected by the strand filter were seen

    `count_all` is the number of samples that carried a rejected kmer. Their occurrences are part
    of the per-sample counts but not of the histogram, so they have to leave the difference the
    cloud is derived from.
    """
    if not Path(path).exists():
        return 0
    table = pd.read_csv(path, sep='\t')
    return int(table["count_all"].sum()) if "count_all" in table.columns else 0


def spectrum(shareness, sample_counts, no_pass=0, mac=2):
    """the full sharing histogram, the kmers seen in a single sample included

    MAC is what keeps a kmer out of the table: with the default of 2 the kmers seen in a single
    sample are missing from `shareness`, and their number is the occurrences the samples counted
    minus the occurrences the histogram accounts for. With a larger MAC that difference mixes
    several classes (N1 + 2*N2 + ...) and is not a number of kmers, so the class is left unknown.
    """
    table = shareness[shareness["samples_carrying"] >= 1].copy()
    table["kmers"] = table["kmers"].astype("Int64")
    table.loc[table["samples_carrying"] < mac, "kmers"] = pd.NA

    saved = sample_counts["kmers_saved"]
    if mac == 2 and saved.notna().all() and len(saved):
        occurrences = (shareness["samples_carrying"] * shareness["kmers"]).sum()
        cloud = int(saved.sum()) - int(occurrences) - no_pass
        table.loc[table["samples_carrying"] == 1, "kmers"] = cloud

    known = table["kmers"].sum()
    table["percentage"] = (table["kmers"] / known * 100).round(2) if known else pd.NA
    return table.reset_index(drop=True)


def soft_core_threshold(samples, fraction):
    """the smallest number of samples a soft-core kmer is carried by

    `fraction` is a share of the samples (0.95 is the usual one). It is never the whole set: a
    kmer carried by every sample is the core, and the soft-core is what comes just under it, so
    with few samples the threshold falls back to N-1.
    """
    return max(2, min(samples - 1, -(-int(round(fraction * 100)) * samples // 100)))


def composition(table, samples, fraction=0.95):
    """core / soft-core / shell / cloud, in the words of a pangenome"""
    soft = soft_core_threshold(samples, fraction)
    carrying, kmers = table["samples_carrying"], table["kmers"]
    # where the shell starts is where the table starts: with a MAC over 2 the classes under it
    # hold no number at all, and saying "2 to ..." would name kmers that were never counted
    shared = carrying[(carrying >= 2) & kmers.notna()]
    first = int(shared.min()) if len(shared) else 2
    classes = [
        ("core (every sample)", carrying == samples),
        (f"soft-core ({soft} samples or more)", (carrying >= soft) & (carrying < samples)),
        (f"shell, dispensable ({first} to {soft - 1} samples)", (carrying >= 2) & (carrying < soft)),
        ("cloud, specific (a single sample)", carrying == 1),
    ]
    rows = []
    known = kmers.sum()
    for name, chosen in classes:
        number = kmers[chosen].sum() if kmers[chosen].notna().any() else pd.NA
        rows.append({"kmers of the study": name, "kmers": number,
                     "percentage": round(float(number) / known * 100, 2)
                     if known and number is not pd.NA else pd.NA})
    return pd.DataFrame(rows)


def comb_ratio(top, bottom, drawn):
    """C(top, drawn) / C(bottom, drawn), without building numbers of a thousand digits"""
    if drawn > top:
        return 0.0
    ratio = 1.0
    for step in range(drawn):
        ratio *= (top - step) / (bottom - step)
    return ratio


def growth(table, samples):
    """the kmers m samples would hold, and the kmers all of them would share

    Both are exact expectations over every subset of m samples, from the histogram alone: no
    permutation is drawn and no matrix is read.
    """
    if table["kmers"].isna().any():
        return pd.DataFrame(columns=["samples", "pangenome", "core"])
    counts = dict(zip(table["samples_carrying"], table["kmers"]))
    rows = []
    for drawn in range(1, samples + 1):
        union = sum(number * (1 - comb_ratio(samples - carrying, samples, drawn))
                    for carrying, number in counts.items())
        core = sum(number * comb_ratio(carrying, samples, drawn)
                   for carrying, number in counts.items())
        rows.append({"samples": drawn, "pangenome": round(union), "core": round(core)})
    return pd.DataFrame(rows)


def funnel(table, sample_counts, mac):
    """where the kmers of the samples went, from what the samples counted to the table"""
    carrying, kmers = table["samples_carrying"], table["kmers"]
    samples = int(carrying.max())
    distinct = kmers.sum() if kmers.notna().all() else pd.NA
    # the first line counts a kmer once per sample that carries it: it is not a share of the
    # distinct kmers, and a percentage next to it would read as one
    rows = [("counted in the samples, added up", sample_counts["kmers_saved"].sum(), False),
            ("distinct kmers", distinct, True),
            ("seen in a single sample (cloud)", kmers[carrying == 1].sum()
             if kmers[carrying == 1].notna().all() else pd.NA, True),
            (f"in the table, seen in {mac} samples or more", kmers[carrying >= mac].sum(), True),
            ("in every sample (core)", kmers[carrying == samples].sum(), True)]
    table = pd.DataFrame([row[:2] for row in rows], columns=["kmers of the run", "kmers"])
    table["percentage"] = [round(float(number) / distinct * 100, 2)
                           if share and distinct is not pd.NA and number is not pd.NA else pd.NA
                           for _, number, share in rows]
    return table


def main():
    parser = argparse.ArgumentParser(description='how the kmers are shared between the samples')
    parser.add_argument('-t', '--table', required=True,
                        help="the 2.KMERS_TABLE directory of the run")
    parser.add_argument('-l', '--logs', nargs='+', required=True,
                        help="the logs of kmers_gwas_per_sample (*_KMERS_MODULE.e)")
    parser.add_argument('--mac', type=int, default=2,
                        help="PARAMS/KMERS_MODULE/MAC, the smallest number of samples a kmer of "
                             "the table is carried by (default 2)")
    parser.add_argument('--soft-core', type=float, default=0.95,
                        help="PARAMS/KMERS_MODULE/SOFT_CORE, the share of the samples a kmer is "
                             "carried by to be soft-core (default 0.95); the core itself is left "
                             "out of it, so with few samples the threshold falls back to N-1")
    parser.add_argument('-o', '--output', required=True,
                        help="where kmers_by_sample.tsv, kmers_sharing.tsv and "
                             "kmers_pangenome.tsv are written")
    args = parser.parse_args()
    if not 0 < args.soft_core <= 1:
        parser.error(f"--soft-core is a share of the samples, between 0 and 1, not {args.soft_core}")

    table_dir, output_dir = Path(args.table), Path(args.output)
    sample_counts = read_sample_counts(args.logs)
    shareness = read_shareness(table_dir / "kmers_to_use.shareness")
    no_pass = read_no_pass(table_dir / "kmers_to_use.no_pass_kmers")
    samples = int(shareness["samples_carrying"].max())

    sharing = spectrum(shareness, sample_counts, no_pass, args.mac)
    curves = growth(sharing, samples)

    output_dir.mkdir(parents=True, exist_ok=True)
    sample_counts.to_csv(output_dir / "kmers_by_sample.tsv", sep='\t')
    sharing.to_csv(output_dir / "kmers_sharing.tsv", index=False, sep='\t')
    curves.to_csv(output_dir / "kmers_pangenome.tsv", index=False, sep='\t')

    print(funnel(sharing, sample_counts, args.mac).to_string(index=False))
    print()
    print(composition(sharing, samples, args.soft_core).to_string(index=False))
    missing = sample_counts[sample_counts.isna().any(axis=1)]
    if len(missing):
        print(f"\ncounts missing in the log of: {', '.join(missing.index)}")
    if not len(curves):
        print(f"\nthe kmers seen in a single sample are not known (MAC is {args.mac}, not 2), "
              "so neither the number of distinct kmers nor the growth of the pangenome is written")
    else:
        print(f"\n{len(curves)} points of the pangenome growth written")


if __name__ == '__main__':
    main()

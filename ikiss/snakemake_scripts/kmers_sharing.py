#!/usr/bin/env python3
"""
kmers_sharing.py says how the kmers of a run are shared between the samples: how many are in every
sample (core), in most of them (soft-core), in some (shell) or in a single one (cloud), and how the
pangenome would grow with more samples.

With --groups it does the same for every group of SAMPLES_FILE, from the histogram
kmers_to_use_by_group wrote for it.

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


def composition(table, samples, fraction=0.95, mac=2, analysed=None):
    """how many kmers the study holds, how many the methods work on, and how they are shared

    The table is read from the top down: every kmer of the study, then the ones that reached the
    bed files (`analysed`: what PCADAPT, LFMM and sNMF see), then the two classes a MAC leaves
    room for. The soft-core holds the core here: a kmer carried by every sample and one carried by
    all but one say the same thing about the samples.
    """
    soft = soft_core_threshold(samples, fraction)
    carrying, kmers = table["samples_carrying"], table["kmers"]
    # where the shell starts is where the table starts: with a MAC over 2 the classes under it
    # hold no number at all, and saying "2 to ..." would name kmers that were never counted
    shared = carrying[(carrying >= mac) & kmers.notna()]
    first = int(shared.min()) if len(shared) else mac
    known = kmers.sum()

    def share(number):
        return round(float(number) / known * 100, 2) if known and number is not pd.NA else pd.NA

    complete = kmers.notna().all()
    rows = [{"kmers of the study": "all of them",
             "kmers": known if complete else pd.NA,
             "percentage": 100.0 if complete else pd.NA}]
    if analysed is not None:
        rows.append({"kmers of the study": "used after the filters (MAC, P, MAF)",
                     "kmers": analysed, "percentage": share(analysed)})
    for name, chosen in ((f"soft-core ({soft} samples or more)", carrying >= soft),
                         (f"shell ({first} to {soft - 1} samples)",
                          (carrying >= mac) & (carrying < soft))):
        number = kmers[chosen].sum() if kmers[chosen].notna().any() else pd.NA
        rows.append({"kmers of the study": name, "kmers": number, "percentage": share(number)})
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


def read_groups(samples_file):
    """the samples of every group of SAMPLES_FILE"""
    table = pd.read_csv(samples_file, sep='\t', dtype=str)
    return {group: list(members) for group, members in table.groupby("group")["accession_id"]}


def by_group(histograms, samples_file, logs, mac=2):
    """the sharing and the pangenome of every group, from its kmers_to_use.shareness

    The group is the name of the directory of its histogram.
    The number of samples comes from SAMPLES_FILE, not from the histogram: a group is filtered
    on its own samples (MAC, P), so it is not a slice of the whole run.
    """
    members = read_groups(samples_file)
    counts = read_sample_counts(logs)
    sharings, curves = [], []
    for histogram in sorted(histograms):
        directory = Path(histogram).parent
        group = directory.name
        samples = members[group]
        sharing = spectrum(read_shareness(directory / "kmers_to_use.shareness"),
                           counts.loc[counts.index.intersection(samples)],
                           read_no_pass(directory / "kmers_to_use.no_pass_kmers"), mac)
        sharing = sharing[sharing["samples_carrying"] <= len(samples)]
        sharings.append(sharing.assign(group=group))
        curves.append(growth(sharing, len(samples)).assign(group=group))
    sharing_columns = ["group", "samples_carrying", "kmers", "percentage"]
    curve_columns = ["group", "samples", "pangenome", "core"]
    sharing = pd.concat(sharings)[sharing_columns] if sharings else pd.DataFrame(columns=sharing_columns)
    curve = pd.concat(curves)[curve_columns] if curves else pd.DataFrame(columns=curve_columns)
    return sharing, curve


def main():
    parser = argparse.ArgumentParser(description='how the kmers are shared between the samples')
    parser.add_argument('-t', '--table', default=None,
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
    parser.add_argument('--analysed', type=int, default=None,
                        help="how many kmers reached the bed files of 3.TABLE2BED, the ones the "
                             "methods work on (the kmers_in_the_beds column of "
                             "kmers_jaccard.tsv); the row is left out without it")
    parser.add_argument('-g', '--groups', nargs='+', default=None,
                        help="the kmers_to_use.shareness of every group, in a directory named "
                             "after the group: only kmers_sharing_by_group.tsv and "
                             "kmers_pangenome_by_group.tsv are written then, -t is not read")
    parser.add_argument('-s', '--samples-file', default=None,
                        help="SAMPLES_FILE, the samples of every group (needed with --groups)")
    parser.add_argument('-o', '--output', required=True,
                        help="where kmers_by_sample.tsv, kmers_sharing.tsv and "
                             "kmers_pangenome.tsv are written")
    args = parser.parse_args()
    if args.groups:
        if not args.samples_file:
            parser.error("--groups needs --samples-file")
        sharing, curves = by_group(args.groups, args.samples_file, args.logs, args.mac)
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        sharing.to_csv(output_dir / "kmers_sharing_by_group.tsv", index=False, sep='\t')
        curves.to_csv(output_dir / "kmers_pangenome_by_group.tsv", index=False, sep='\t')
        print(f"kmer sharing of {sharing['group'].nunique()} groups written")
        return
    if not args.table:
        parser.error("-t/--table is needed without --groups")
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

    # --analysed is the number of kmers in the bed files, which kmers_jaccard.py counts: this
    # script never reads them, so without it the table simply has one row less
    print(composition(sharing, samples, args.soft_core, args.mac, args.analysed).to_string(index=False))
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

#!/usr/bin/env python3
"""
kmers_jaccard.py measures how alike the samples of a group are, without a reference: inside a
group, it computes the mean Jaccard similarity between the presence patterns of pairs of kmers,
the samples of the group being the binary features. A group whose samples carry the same kmers
gives patterns that look alike and a high index; a diverse group scatters them and the index drops.

It reads the PLINK files of 3.TABLE2BED, where kmers_table_to_bed wrote the presence/absence of
every kmer of the table. Those files hold the kmers the MAC left in, so the index is computed on
the kmers that vary: a kmer carried by everybody has the same pattern as every other one and would
only push the index towards 1.

With n samples in a group there are at most 2^n presence patterns, so counting the patterns and
weighting the pairs gives the same number as comparing every pair of kmers, in a fraction of the
time.
Used for iKISS pipeline
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

BED_MAGIC = b"\x6c\x1b\x01"
# PLINK stores two bits per sample, which read as a number give its four codes: 00 homozygous for
# the first allele, 01 missing, 10 heterozygous, 11 homozygous for the second one.
# kmers_table_to_bed writes only 00 and 11, and 11 is the kmer being there: checked cell by cell
# against `filter_kmers` on the datatest, 700 of 700 values agree.
PRESENT = 0b11


def read_fam(prefix):
    """the samples of a bed, in the order their two bits appear"""
    fam = pd.read_csv(f"{prefix}.fam", sep=r"\s+", header=None)
    return fam[0].astype(str).tolist()


def decode(raw, samples):
    """the presence/absence block of a chunk of variants, one row per kmer"""
    bits = np.unpackbits(raw, axis=1, bitorder="little").reshape(raw.shape[0], -1, 2)
    codes = bits[:, :, 0] + 2 * bits[:, :, 1]
    return codes[:, :samples] == PRESENT


def count_patterns(beds, samples, columns, chunk=None):
    """how many kmers carry each presence pattern, over every bed of the run

    The beds are read in chunks and only the pattern counts are kept, so the memory does not
    depend on the number of kmers.
    """
    row_bytes = (samples + 3) // 4
    # a chunk of about 50 MB once unpacked, whatever the number of samples
    chunk = chunk or max(1, 50_000_000 // (row_bytes * 8))
    counts, kmers = {}, 0
    for bed in beds:
        with open(bed, "rb") as handle:
            if handle.read(3) != BED_MAGIC:
                raise ValueError(f"{bed} does not start like a PLINK bed file")
            while True:
                raw = np.fromfile(handle, dtype=np.uint8, count=chunk * row_bytes)
                if not raw.size:
                    break
                raw = raw.reshape(-1, row_bytes)
                kmers += raw.shape[0]
                block = decode(raw, samples)[:, columns]
                packed = np.packbits(block, axis=1)
                patterns, number = np.unique(packed, axis=0, return_counts=True)
                for pattern, count in zip(patterns, number):
                    key = pattern.tobytes()
                    counts[key] = counts.get(key, 0) + int(count)
    return counts, kmers


def patterns_and_counts(counts, samples, drop_absent=True):
    """the distinct patterns as a boolean matrix, with the kmers each of them stands for"""
    if not counts:
        return np.zeros((0, samples), dtype=bool), np.zeros(0, dtype=np.int64)
    keys = sorted(counts)
    packed = np.frombuffer(b"".join(keys), dtype=np.uint8).reshape(len(keys), -1)
    patterns = np.unpackbits(packed, axis=1)[:, :samples].astype(bool)
    number = np.array([counts[key] for key in keys], dtype=np.int64)
    if drop_absent:
        # a kmer no sample of the group carries has a Jaccard of 0 with every kmer they do carry:
        # keeping it makes the index measure what the group lacks, not how alike its samples are
        carried = patterns.any(axis=1)
        patterns, number = patterns[carried], number[carried]
    return patterns, number


def similarity_matrix(patterns):
    """the Jaccard similarity between every pair of patterns"""
    binary = patterns.astype(np.int32)
    intersection = binary @ binary.T
    sizes = binary.sum(axis=1)
    union = sizes[:, None] + sizes[None, :] - intersection
    # two patterns nobody carries have no union: scipy calls that a distance of 0, so a
    # similarity of 1, and we keep the same convention
    return np.where(union > 0, intersection / np.maximum(union, 1), 1.0)


def sample_pairs(patterns, number, pairs, seed):
    """Jaccard of `pairs` pairs of kmers drawn at random, for a group with too many patterns"""
    generator = np.random.default_rng(seed)
    weights = number / number.sum()
    values = np.empty(pairs, dtype=float)
    step = max(1, 20_000_000 // max(1, patterns.shape[1]))
    done = 0
    while done < pairs:
        size = min(step, pairs - done)
        left = generator.choice(len(number), size=size, p=weights)
        right = generator.choice(len(number), size=size, p=weights)
        intersection = np.logical_and(patterns[left], patterns[right]).sum(axis=1)
        union = np.logical_or(patterns[left], patterns[right]).sum(axis=1)
        values[done:done + size] = np.where(union > 0, intersection / np.maximum(union, 1), 1.0)
        done += size
    return values, np.full(pairs, 1 / pairs)


def weighted_quantiles(values, weights, wanted):
    """the quantiles of a distribution given as values and their weights"""
    order = np.argsort(values)
    values, weights = values[order], weights[order]
    cumulated = np.cumsum(weights)
    cumulated /= cumulated[-1]
    return np.interp(wanted, cumulated, values)


def jaccard(counts, samples, drop_absent=True, pattern_limit=4096, pairs=10_000_000, seed=0):
    """the index of one group, with the distribution the report draws a box from"""
    patterns, number = patterns_and_counts(counts, samples, drop_absent)
    if not len(number):
        return None, None
    if len(number) <= pattern_limit:
        matrix = similarity_matrix(patterns)
        total = number.sum()
        values = matrix.ravel()
        weights = np.outer(number, number).ravel() / float(total) ** 2
        exact = True
    else:
        values, weights = sample_pairs(patterns, number, pairs, seed)
        exact = False
    mean = float(values @ weights)
    deviation = float(np.sqrt(np.maximum(0.0, (weights * (values - mean) ** 2).sum())))
    low, first, median, third, high = weighted_quantiles(values, weights, [0.05, 0.25, 0.5, 0.75, 0.95])
    summary = {"kmers": int(number.sum()), "patterns": int(len(number)),
               "jaccard_similarity": round(mean, 6), "median": round(float(median), 6),
               "q1": round(float(first), 6), "q3": round(float(third), 6),
               "p5": round(float(low), 6), "p95": round(float(high), 6),
               "std": round(deviation, 6),
               "cv": round(deviation / mean, 6) if mean else None,
               "exact": exact}
    # the distribution is kept as its distinct values: the box needs no more, and the pairs of a
    # big group would make a file of millions of identical numbers
    rounded = np.round(values, 4)
    kept, index = np.unique(rounded, return_inverse=True)
    distribution = pd.DataFrame({"similarity": kept,
                                 "weight": np.bincount(index, weights=weights, minlength=len(kept))})
    return summary, distribution


def main():
    parser = argparse.ArgumentParser(description='Jaccard similarity of the kmers inside each group')
    parser.add_argument('-b', '--bed', required=True, help="the 3.TABLE2BED directory of the run")
    parser.add_argument('-s', '--samples', required=True,
                        help="SAMPLES_FILE, tab separated, with accession_id and group")
    parser.add_argument('-o', '--output', required=True, help="one line per group (tsv)")
    parser.add_argument('-d', '--distribution',
                        help="the similarities and their weights, what the report draws (tsv)")
    parser.add_argument('--keep-absent', action='store_true',
                        help="keep the kmers no sample of the group carries; they are dropped by "
                             "default, they say what the group lacks and not how alike it is")
    parser.add_argument('--pattern-limit', type=int, default=4096,
                        help="over that many distinct patterns in a group, the pairs are drawn "
                             "instead of all being counted (default 4096)")
    parser.add_argument('--pairs', type=int, default=10_000_000,
                        help="pairs drawn in that case (default 10000000)")
    parser.add_argument('--seed', type=int, default=0, help="seed of that draw")
    parser.add_argument('--chunk', type=int, help="kmers read at once from a bed file")
    args = parser.parse_args()

    beds = sorted(Path(args.bed).glob("*.bed"))
    if not beds:
        raise SystemExit(f"no bed file in {args.bed}")
    order = read_fam(str(beds[0])[:-4])
    groups = pd.read_csv(args.samples, sep='\t')
    unknown = set(groups["accession_id"].astype(str)) - set(order)
    if unknown:
        print(f"not in the bed files, left out: {', '.join(sorted(unknown))}")

    rows, distributions = [], []
    for group, members in groups.groupby("group")["accession_id"]:
        members = [str(name) for name in members if str(name) in order]
        if len(members) < 2:
            print(f"group {group}: {len(members)} sample, no pair of samples to compare, skipped")
            continue
        columns = [order.index(name) for name in members]
        counts, kmers = count_patterns(beds, len(order), columns, args.chunk)
        summary, distribution = jaccard(counts, len(columns), not args.keep_absent,
                                        args.pattern_limit, args.pairs, args.seed)
        if summary is None:
            print(f"group {group}: no kmer carried by any of its samples, skipped")
            continue
        rows.append({"group": group, "samples": len(members),
                     "kmers_in_the_beds": kmers, "informative_kmers": summary.pop("kmers"),
                     **summary})
        distributions.append(distribution.assign(group=group))

    table = pd.DataFrame(rows)
    table.to_csv(args.output, index=False, sep='\t')
    if args.distribution and distributions:
        pairs = pd.concat(distributions, ignore_index=True)
        pairs[["group", "similarity", "weight"]].to_csv(args.distribution, index=False, sep='\t')
    print(table.to_string(index=False) if len(table) else "no group with two samples or more")


if __name__ == '__main__':
    main()

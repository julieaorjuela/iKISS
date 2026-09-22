#!/usr/bin/env python3
"""
benchmark_stats.py summarises the benchmark files snakemake writes for every job of the run: how
long each rule took and how much memory it needed at its peak. One line per rule, which is what
sizing the resources of a cluster profile asks for.
Used for iKISS pipeline
"""
import argparse
from pathlib import Path

import pandas as pd

# what snakemake writes in a benchmark file, and what we keep of it. Times are seconds, memory
# and io are MB. A value snakemake could not measure is a dash.
NUMBERS = ["s", "max_rss", "max_vms", "max_uss", "max_pss", "io_in", "io_out", "mean_load", "cpu_time"]


def step_name(benchmark, directory):
    """The rule a benchmark file belongs to.

    iKISS writes `BENCHMARK/<rule>/<wildcards>.txt`, so the rule is the directory. A run made
    with an older version has every file directly in `BENCHMARK/`, with the step in capitals at
    the end of the name (`Clone12_KMERS_MODULE.txt`): that tail is then the best we can do.
    """
    relative = benchmark.relative_to(directory)
    if len(relative.parts) > 1:
        return relative.parts[0]
    tail = []
    for token in reversed(relative.stem.split("_")):
        if token == "":
            continue
        if not token.isupper():
            break
        tail.insert(0, token)
    return "_".join(tail) or relative.stem


def read_benchmarks(directory):
    """every job of the run, one line each, with the rule it belongs to

    The number of files left out of the count is in `frame.attrs["ignored"]`.
    """
    directory = Path(directory)
    benchmarks = sorted(directory.rglob("*.txt"))
    # a directory written by an older version of iKISS holds the files of a rule that has not
    # been run again since, with a name we can only guess at: as soon as the new layout is there,
    # they are left out, otherwise the same rule would be counted twice under two names
    nested = [benchmark for benchmark in benchmarks
              if len(benchmark.relative_to(directory).parts) > 1]
    ignored = len(benchmarks) - len(nested)
    if nested:
        benchmarks = nested
    else:
        ignored = 0
    jobs = []
    for benchmark in benchmarks:
        try:
            table = pd.read_csv(benchmark, sep='\t', na_values=["-"])
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            continue
        if "s" not in table.columns:
            # not a benchmark file
            continue
        table = table.assign(rule=step_name(benchmark, directory),
                             job=benchmark.stem)
        jobs.append(table)
    if not jobs:
        jobs = pd.DataFrame(columns=["rule", "job"] + NUMBERS)
    else:
        jobs = pd.concat(jobs, ignore_index=True)
        for column in NUMBERS:
            if column not in jobs.columns:
                jobs[column] = pd.NA
            jobs[column] = pd.to_numeric(jobs[column], errors='coerce')
        jobs = jobs[["rule", "job"] + NUMBERS]
    jobs.attrs["ignored"] = ignored
    return jobs


def human_time(seconds):
    """seconds as h:mm:ss, the format of the benchmark files"""
    if pd.isna(seconds):
        return ""
    seconds = int(round(seconds))
    return f"{seconds // 3600}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}"


def human_duration(seconds):
    """seconds as a duration a reader does not have to convert: `45 s`, `2 min 05 s`, `3 h 12 min`"""
    if pd.isna(seconds):
        return ""
    seconds = float(seconds)
    if seconds < 10:
        return f"{seconds:.1f} s"
    if seconds < 60:
        return f"{seconds:.0f} s"
    minutes, second = divmod(int(round(seconds)), 60)
    if minutes < 60:
        return f"{minutes} min {second:02d} s"
    hours, minute = divmod(minutes, 60)
    if hours < 24:
        return f"{hours} h {minute:02d} min"
    days, hour = divmod(hours, 24)
    return f"{days} d {hour:02d} h"


def human_memory(megabytes):
    """MB as the unit the number is really in: `285 MB`, `1.4 GB`"""
    if pd.isna(megabytes):
        return ""
    if megabytes >= 1024:
        return f"{megabytes / 1024:.1f} GB"
    return f"{megabytes:.0f} MB"


def readable(summary):
    """the summary as a table to read: durations and memory written out, and the share of the
    compute every rule takes, which is what says where the time of a run really goes"""
    columns = ["rule", "jobs", "total time", "share", "mean time", "longest job",
               "peak memory", "cpu time"]
    if not len(summary):
        return pd.DataFrame(columns=columns)
    total = summary["total_s"].sum()
    table = pd.DataFrame({
        "rule": summary["rule"],
        "jobs": summary["jobs"],
        "total time": summary["total_s"].apply(human_duration),
        "share": (summary["total_s"] / total * 100).apply(lambda part: f"{part:.1f}%") if total else "",
        "mean time": summary["mean_s"].apply(human_duration),
        "longest job": summary["max_s"].apply(human_duration),
        "peak memory": summary["max_rss_mb"].apply(human_memory),
        "cpu time": summary["cpu_s"].apply(human_duration),
    })
    return table[columns]


def summarise(jobs):
    """one line per rule: its jobs, the time they took and the memory the greediest one needed"""
    columns = ["rule", "jobs", "total_s", "total_time", "mean_s", "max_s", "max_time",
               "max_rss_mb", "mean_rss_mb", "cpu_s", "mean_load", "io_in_mb", "io_out_mb"]
    if not len(jobs):
        return pd.DataFrame(columns=columns)
    grouped = jobs.groupby("rule")
    summary = pd.DataFrame({
        "jobs": grouped["s"].size(),
        "total_s": grouped["s"].sum().round(2),
        "mean_s": grouped["s"].mean().round(2),
        "max_s": grouped["s"].max().round(2),
        # the peak: the memory to ask for is the one of the greediest job of the rule, never the mean
        "max_rss_mb": grouped["max_rss"].max().round(2),
        "mean_rss_mb": grouped["max_rss"].mean().round(2),
        "cpu_s": grouped["cpu_time"].sum().round(2),
        "mean_load": grouped["mean_load"].mean().round(2),
        "io_in_mb": grouped["io_in"].sum().round(2),
        "io_out_mb": grouped["io_out"].sum().round(2),
    })
    summary["total_time"] = summary["total_s"].apply(human_time)
    summary["max_time"] = summary["max_s"].apply(human_time)
    summary = summary.reset_index().sort_values("total_s", ascending=False, ignore_index=True)
    return summary[columns]


def main():
    parser = argparse.ArgumentParser(description='time and peak memory of every rule of a run')
    parser.add_argument('-b', '--benchmark', required=True,
                        help="the BENCHMARK directory of the run")
    parser.add_argument('-o', '--output', required=True, help="one line per rule (tsv)")
    parser.add_argument('-j', '--jobs', help="one line per job, to find the greediest one (tsv)")
    args = parser.parse_args()

    jobs = read_benchmarks(args.benchmark)
    summary = summarise(jobs)
    summary.to_csv(args.output, index=False, sep='\t')
    if args.jobs:
        jobs.sort_values("s", ascending=False, ignore_index=True).to_csv(args.jobs, index=False, sep='\t')

    if not len(jobs):
        print(f"no benchmark file in {args.benchmark}")
        return
    print(readable(summary).to_string(index=False))
    print(f"\n{len(jobs)} jobs in {summary.shape[0]} rules")
    if jobs.attrs.get("ignored"):
        print(f"{jobs.attrs['ignored']} benchmark files of an older run are not counted: they are "
              f"directly in {args.benchmark}, not in a directory named after their rule")
    print(f"cpu time of the run : {human_duration(summary['cpu_s'].sum())}")
    print(f"if every job had run one after the other : {human_duration(summary['total_s'].sum())}")
    greediest = jobs.loc[jobs["max_rss"].idxmax()] if jobs["max_rss"].notna().any() else None
    if greediest is not None:
        print(f"peak memory : {human_memory(greediest['max_rss'])}, "
              f"by {greediest['rule']} ({greediest['job']})")


if __name__ == '__main__':
    main()

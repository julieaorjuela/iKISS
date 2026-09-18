#!/usr/bin/env python3
"""
Build the DATATEST climate files used to test the GENOME_OFFSET module.

Real climate files (one reference + historical/future files per climate model) are
subsampled to N accessions shared by every file, and these accessions are renamed to
the DATATEST sample names. The genotype/climate pairing is meaningless, only the file
structure is real: it is a smoke test, not a biological dataset.

Writes into OUTPUT_DIR the subsampled CSV files (original format kept) and a
climat.txt manifest (model, reference, past, future) with paths relative to it.
"""
import argparse
import random
import re
from pathlib import Path

import pandas as pd

REFERENCE_GLOB = "climatemetrics_*.csv"
MODEL_REGEX = re.compile(r"climate_.*?_(?P<model>[^_]+)model_.*_(?P<period>historical|ssp\d+)_.*\.csv$")


def read_climate(path):
    """Read a climate CSV, keeping its unnamed index column if it has one."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    # pandas names an empty header "Unnamed: 0": restore it so the output keeps the original format
    return df.rename(columns=lambda col: "" if col.startswith("Unnamed:") else col)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--clim-dir", required=True, help="directory with the real climate CSV files")
    parser.add_argument("--samples", required=True, help="SAMPLES_FILE or PHENOTYPE_FILE of DATATEST (accession_id column)")
    parser.add_argument("--output-dir", required=True, help="output directory (e.g. DATATEST/climate)")
    parser.add_argument("--seed", type=int, default=42, help="seed used to draw accessions (default: 42)")
    args = parser.parse_args()

    clim_dir = Path(args.clim_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    samples = sorted(pd.read_csv(args.samples, sep="\t", dtype=str)["accession_id"])

    references = sorted(clim_dir.glob(REFERENCE_GLOB))
    if len(references) != 1:
        raise SystemExit(f"expected one {REFERENCE_GLOB} file in {clim_dir}, found {len(references)}")
    reference = references[0]

    # model -> {"historical": path, "sspXXX": path}
    models = {}
    for path in sorted(clim_dir.glob("climate_*.csv")):
        match = MODEL_REGEX.search(path.name)
        if match:
            models.setdefault(match["model"], {})[match["period"]] = path
    models = {m: p for m, p in models.items() if "historical" in p and len(p) == 2}
    if not models:
        raise SystemExit(f"no complete historical/future pair found in {clim_dir}")

    tables = {path: read_climate(path) for path in [reference] + [p for pair in models.values() for p in pair.values()]}

    shared = set.intersection(*(set(df["accession"]) for df in tables.values()))
    if len(shared) < len(samples):
        raise SystemExit(f"only {len(shared)} accessions shared by all files, {len(samples)} needed")
    drawn = random.Random(args.seed).sample(sorted(shared), len(samples))
    renaming = dict(zip(drawn, samples))

    for path, df in tables.items():
        subset = df[df["accession"].isin(renaming)].copy()
        subset["accession"] = subset["accession"].map(renaming)
        subset.sort_values("accession").to_csv(out_dir / path.name, index=False)

    manifest = []
    for model, pair in sorted(models.items()):
        scenario, future = next((period, p) for period, p in pair.items() if period != "historical")
        manifest.append({"model": f"{model}_{scenario}",
                         "reference": reference.name,
                         "past": pair["historical"].name,
                         "future": future.name})
    pd.DataFrame(manifest).to_csv(out_dir / "climat.txt", sep="\t", index=False)

    print(f"{len(samples)} accessions, {len(models)} models written to {out_dir}")
    for original, sample in renaming.items():
        print(f"  {original} -> {sample}")


if __name__ == "__main__":
    main()

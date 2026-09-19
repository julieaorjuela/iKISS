#!/usr/bin/env python3
"""
genome_offset_models.py puts the genomic offsets of every climate scenario side by side, one
column per model, so they can be compared: a sample with a high offset whatever the model is a
robust result, one that only stands out for a single model is not.
Used for iKISS pipeline
"""
import argparse
from pathlib import Path

import pandas as pd

parser = argparse.ArgumentParser(description='genomic offsets of all the climate scenarios')
parser.add_argument('--offsets', nargs='+', required=True,
                    help="genome_offset.tsv of every model, in 18.GENOME_OFFSET/{model}/")
parser.add_argument('--output', required=True, help="offsets of all the models (tsv)")
args = parser.parse_args()

offsets = None
for path in sorted(args.offsets):
    # 18.GENOME_OFFSET/{model}/genome_offset.tsv
    model = Path(path).resolve().parent.name
    model_offsets = pd.read_csv(path, sep='\t').rename(columns={"offset": model})
    offsets = model_offsets if offsets is None else offsets.merge(model_offsets, on="accession", how="outer")

models = [column for column in offsets.columns if column != "accession"]
offsets["mean_offset"] = offsets[models].mean(axis=1).round(6)
offsets["sd_offset"] = offsets[models].std(axis=1).round(6) if len(models) > 1 else 0.0
offsets = offsets.sort_values("mean_offset", ascending=False, ignore_index=True)
offsets.to_csv(args.output, index=False, sep='\t')

print(f"{len(offsets)} accessions and {len(models)} models: {', '.join(models)}")

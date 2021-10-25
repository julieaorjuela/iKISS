#!/usr/bin/env python3
import sys
import argparse
import random
"""
split a bed file into a set of overlapping segments
"""

parser = argparse.ArgumentParser(description='Partition a genome into a set of overlapping segments')
parser.add_argument('--list-length', type=int, default=10000)
parser.add_argument('--file-length', type=int, default=10000000)
parser.add_argument('--output-file', help="output file")
args = parser.parse_args()

SEGMENT_LENGTH = args.list_length
FILE_LENGTH = args.file_length
MIN_LIST_LENGTH = 5000
OUTPUT_FILE = args.output_file

res = [random.randrange(1, FILE_LENGTH, 1) for i in range(FILE_LENGTH)]
n = SEGMENT_LENGTH
final = [res[i * n:(i + 1) * n] for i in range((len(res) + n - 1) // n)]
print(final)

with open(OUTPUT_FILE, "w") as output:
    output.write(str(final))
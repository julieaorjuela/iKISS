#!/usr/bin/env python3
import argparse
import random

"""
split_bed.py needs number of kmers (int) contained in a bed file (--file-length)
it randomises kmers number and split this random list into several sub-lists
each list will be used to run a PCA using only kmers selected in output list
used for KIsS pipeline
"""
parser = argparse.ArgumentParser(description='Partition a genome into a set of overlapping segments')
parser.add_argument('--list-length', type=int, default=10000)
parser.add_argument('--file-length', type=int, default=10000000)
parser.add_argument('--output-name', help="output name")
parser.add_argument('--output-dir', help="output dir")
args = parser.parse_args()

SEGMENT_LENGTH = args.list_length
FILE_LENGTH = args.file_length
MIN_LIST_LENGTH = 5000
OUTPUT_NAME = args.output_name
DIR = args.output_dir

# doing a list with random numbers
res = [random.randrange(1, FILE_LENGTH, 1) for i in range(FILE_LENGTH)]
n = SEGMENT_LENGTH

# splitting res in segments. Each element will be used to PCA independtly
final = [res[i * n:(i + 1) * n] for i in range((len(res) + n - 1) // n)]

# if last element is less that MIN_LIST_LENGTH, joining two last list and remove last element
if len(final[-1]) < MIN_LIST_LENGTH:
    final[-2] = list(final[-2] + final[-1])
    del final[-1]

# writing each list in a new output txt file (nb files = nb element)
i = 0
for elem in final:
    i = i + 1
    with open(f"{DIR}/{OUTPUT_NAME}/{OUTPUT_NAME}_{i}.txt", "w") as output:
        print(f"{OUTPUT_NAME}\t{i}\t{len(elem)}")
        output.write(f"{str(elem)}\n\n")

# i = 0
# with open(OUTPUT_FILE, "w") as output:
#     for elem in final:
#         i = i+1
#         print(f"{OUTPUT_FILE}\t{i}\t{len(elem)}")
#         output.write(f"{str(elem)}\n\n")
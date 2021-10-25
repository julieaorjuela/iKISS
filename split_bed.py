#!/usr/bin/env python3
import sys
import argparse
from Bio.SeqIO.FastaIO import SimpleFastaParser

"""
split a bed file into a set of overlapping segments
"""

parser = argparse.ArgumentParser(description='Partition a genome into a set of overlapping segments')
parser.add_argument('--draft', help="draft to segment")
parser.add_argument('--segment-length', type=int, default=50000)
parser.add_argument('--overlap-length', type=int, default=200)
parser.add_argument('--output-file', help="output file")
args = parser.parse_args()

DRAFT = args.draft
SEGMENT_LENGTH = args.segment_length
OVERLAP_LENGTH = args.overlap_length
OUTPUT_FILE = args.output_file
MIN_SEGMENT_LENGTH = 5 * OVERLAP_LENGTH

with open(DRAFT, "r") as draft:
    recs = [(title.split(None, 1)[0], len(seq))
            for title, seq in SimpleFastaParser(draft)]

with open(OUTPUT_FILE, "w") as output:
    for name, length in recs:
        n_segments = (length / SEGMENT_LENGTH) + 1
        start = 0
        while start < length:
            end = start + SEGMENT_LENGTH
            # If this segment will end near the end of the contig, extend it to end
            if length - end < MIN_SEGMENT_LENGTH:
                output.write(f"{name}:{start}-{length-1}\n")
                start = length
            else:
                nlen = end + OVERLAP_LENGTH
                output.write(f"{name}:{start}-{nlen}\n")
                start = end

# >>> res = [random.randrange(1, 50, 1) for i in range(50)]
# >>> res
# [27, 19, 19, 28, 24, 21, 49, 46, 15, 14, 46, 5, 44, 33, 48, 39, 21, 13, 34, 15, 10, 47, 14, 48, 5, 27, 40, 34, 21, 16, 7, 15, 33, 19, 2, 24, 16, 2, 2, 15, 34, 40, 5, 25, 9, 22, 7, 23, 24, 16]
# >>> n = 10
# >>> final = [res[i * n:(i + 1) * n] for i in range((len(res) + n - 1) // n )]
# >>> final
# [[5, 17, 3, 27, 25, 6, 38, 5, 27, 44], [39, 45, 42, 42, 12, 35, 11, 40, 29, 30], [9, 11, 41, 36, 9, 35, 7, 36, 12, 1], [3, 1, 19, 48, 35, 45, 32, 23, 27, 30], [47, 40, 9, 35, 24, 26, 8, 2, 4, 43]]

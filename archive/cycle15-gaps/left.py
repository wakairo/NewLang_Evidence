#!/usr/bin/env python3
"""left.py NEWLANGC TREE: f100.tsv again. How many of the programs of each cause get C now (#2548; the list is F's, #2543)."""
import collections
import os
import subprocess
import sys
T = collections.defaultdict(collections.Counter)
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'f100.tsv')):
    k, p = l.rstrip('\n').split('\t')
    c, g = (subprocess.run([sys.argv[1], *o, os.path.join(sys.argv[2], p)], capture_output=True).returncode for o in (['--check'], []))
    T[k]['CHECK refuses' if c else 'no C' if g else 'C'] += 1
H = ('no C', 'C', 'CHECK refuses')
print('| cause | ' + ' | '.join(H) + ' |\n| --- | ---: | ---: | ---: |')
for k in T:
    print(f'| {k} | ' + ' | '.join(str(T[k][x]) for x in H) + ' |')

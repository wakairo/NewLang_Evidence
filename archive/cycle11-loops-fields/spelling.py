#!/usr/bin/env python3
"""spelling.py fields-public.jsonl OUT.tsv: w@field read directly, against the product taken apart. OUT.tsv is written by measure5.py.

Both spellings of one program must end in the same way. Prints the ones that do not, and exits with 1 if there are any."""
import json
import sys

R = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(sys.argv[2])}
G = {}
for z in map(json.loads, open(sys.argv[1])):
    k = tuple(a for a in z['axes'] if not a.startswith('spelling')) + (z['expected'],)
    G.setdefault(k, {})['direct' if 'spelling:direct' in z['axes'] else 'taken-apart'] = R[z['id']][4]
two = {k: v for k, v in G.items() if len(v) == 2}
bad = {k: v for k, v in two.items() if v['direct'] != v['taken-apart']}
for k, v in sorted(bad.items()):
    print(*k, v['direct'], v['taken-apart'], sep='\t')
print(len(two), 'programs in both spellings,', len(bad), 'differ')
sys.exit(bool(bad))

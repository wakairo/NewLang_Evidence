#!/usr/bin/env python3
"""axes.py public.jsonl RESULT.tsv: inputs and results per axis (Markdown). One input carries several axes."""
import collections
import json
import sys

S = [json.loads(l) for l in open(sys.argv[1])]
R = {l.split('\t')[0]: l.rstrip('\n').split('\t')[4] for l in open(sys.argv[2])}
C = collections.defaultdict(collections.Counter)
for z in S:
    for a in ['(all)'] + z['axes'] + z['scope']:
        c = C[a]
        k = z['column'], z['expected']
        c[k] += 1
        c[k, R[z['id']]] += 1
print('| axis | A safe (native) | A unsafe (target check) | B safe (native) | B unsafe (target check) |\n| --- | ---: | ---: | ---: | ---: |')
for a in sorted(C):
    c = C[a]
    cell = lambda x, e, v: f'{c[x, e]} ({c[(x, e), v]})'
    print(f'| {a} |', ' | '.join(cell(x, e, v) for x in 'AB' for e, v in (('safe', 'NATIVE'), ('unsafe', 'target-check'))), '|')

#!/usr/bin/env python3
"""lines.py NEWLANGC SET.jsonl [OUT.tsv]: which line does a diagnostic name? (#2528, 2)

Only wrong functions whose right twin --check accepts in the same place. A program has one fault, and 'lines' are the lines that may be named for it.
  cause        the first line that --check names is the fault
  call         it is in another function: one that leads to the fault
  other        any other line, or none
  cause later  not first, but somewhere in the output"""
import collections
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
nl, Z = sys.argv[1], [json.loads(x) for x in open(sys.argv[2])]


def check(z):
    q = subprocess.run([nl, '--check', '/dev/stdin'], input=z['source'], capture_output=True, text=True, timeout=120)
    return q.returncode, [int(x) for x in re.findall(r'(?m)^\s*(?:note: |at )?(?:/dev/stdin|<[^>]*>):(\d+):', q.stderr)], q.stderr


with ThreadPoolExecutor(os.cpu_count()) as e:
    R = list(e.map(check, Z))
right = {(z['group'], z['variant']) for z, r in zip(Z, R) if z['twin'] == 'ok' and r[0] == 0}
T, K = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
with open(sys.argv[3] if len(sys.argv) > 3 else os.devnull, 'w') as f:
    for z, (c, L, s) in zip(Z, R):
        if not z['lines'] or (z['group'], z['variant']) not in right:
            continue
        o = 'ACCEPTED' if c == 0 else 'cause' if L and L[0] in z['lines'] else 'call' if L and L[0] in z['calls'] and '<v0-entry>' not in s else 'other'
        T[z['variant']][o] += 1
        K[z['group'].split('-')[0]][o] += 1
        T[z['variant']]['cause later'] += o in ('call', 'other') and bool(set(L[1:]) & set(z['lines']))
        T[z['variant']]['call as well'] += o == 'cause' and bool(set(L[1:]) & set(z['calls']))
        print(z['id'], z['group'], z['twin'], z['variant'], o, L[:4], z['lines'], sep='\t', file=f)
H = ('cause', 'call', 'other', 'ACCEPTED', 'cause later', 'call as well')
print('| placed | faults | ' + ' | '.join(H) + ' |\n| --- |' + ' ---: |' * 7)
for k, c in [*sorted(T.items()), ('all', sum(T.values(), collections.Counter()))]:
    print(f'| {k} | {sum(c[x] for x in H[:4])} | ' + ' | '.join(str(c[x]) for x in H) + ' |')
if 'hidden' not in sys.argv[2]:
    print('\nfunctions, in all places:', *(f'{k} {c["cause"]}/{sum(c.values())}' for k, c in sorted(K.items()) if c['cause'] < sum(c.values())), sep='\n')

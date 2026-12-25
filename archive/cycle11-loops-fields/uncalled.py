#!/usr/bin/env python3
"""uncalled.py NEWLANGC FILE.jsonl [...]: the dangerous side of every pair, with an empty main (#2509).

A definition must be refused by itself. When it passes and only a call in main is refused, the pair looks stopped in the
other tables, but a caller with unknown values, or no caller, would let it through. Counted here as ACCEPTED.
The safe side is checked in the same way, so that a refusal says something."""
import collections
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

T = collections.defaultdict(collections.Counter)
Z = [z for f in sys.argv[2:] for z in map(json.loads, open(f))]
main = lambda z: z['source'][:z['source'].index('fn main()')].count('\n') + 1
inside = {z['pair'] for z in Z if z['expected'] == 'unsafe' and z['line'] >= main(z)}  # the mistake is in main itself: nothing to see here
Z = [z for z in Z if z['pair'] not in inside]


def run(z):
    s = z['source'][:z['source'].index('fn main()')] + 'fn main() -> unit { unit }\n'
    return subprocess.run([sys.argv[1], '--check', '/dev/stdin'], input=s, capture_output=True, text=True).returncode == 0


with ThreadPoolExecutor(4) as e:
    R = list(e.map(run, Z))
good = {z['pair']: r for z, r in zip(Z, R) if z['expected'] == 'safe'}
bad = 0
for z, r in zip(Z, R):
    if z['expected'] == 'unsafe':
        t = T[z['column'] + ' ' + z['form'] + ' / ' + z['change']]
        t['pairs'] += 1
        t['safe accepted'] += good[z['pair']]
        t['refused, safe accepted'] += good[z['pair']] and not r
        t['ACCEPTED'] += r
        bad += r
A = sum(T.values(), collections.Counter())
print(dict(A), 'mistake in main, left out:', len(inside))
for k, t in sorted(T.items()):
    if t['ACCEPTED']:
        print(k, dict(t), sep=' | ')
sys.exit(bad > 0)

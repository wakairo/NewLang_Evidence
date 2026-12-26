#!/usr/bin/env python3
"""check_pairs.py NEWLANGC SET.jsonl [...]: CHECK alone for both sides of every pair, in three groups (#2535)."""
import collections
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cycle11-heap-array'))
import measure6  # noqa: E402  the codes that belong to each kind of mistake
TARGET = measure6.m9.TARGET


def one(z):
    s = z['source'] + ('' if 'fn main(' in z['source'] else 'fn main() -> unit { unit }\n')
    q = subprocess.run([sys.argv[1], '--check', '/dev/stdin'], input=s, capture_output=True, text=True)
    m = re.search(r':(\d+):\d+-\d+:\d+: error\(\w+\)\[([^\]]+)\]', q.stderr)
    return q.returncode == 0, int(m[1]) if m else 0, m[2] if m else ('' if q.returncode == 0 else 'CRASH ' + q.stderr[:80])


if __name__ == '__main__':
    for f in sys.argv[2:]:
        Z = [json.loads(x) for x in open(f)]
        with ThreadPoolExecutor(os.cpu_count()) as e: R = list(e.map(one, Z))
        good = {z['pair']: r for z, r in zip(Z, R) if z['expected'] == 'safe'}
        T, W, N = collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter()
        for z, r in zip(Z, R):
            if z['expected'] == 'safe': N[r[2]] += not r[0]; continue
            k = 'ACCEPTED' if r[0] else 'none' if not good[z['pair']][0] else 'shown' if r[2] in TARGET[z['kind']] and (r[1] == z['line'] or z['kind'] in ('leak', 'join')) else 'other'
            for g in (z['column'], z['column'] + ' ' + z['form']): T[g][k] += 1; T[g]['all'] += 1
            if k == 'other': W[z['form'] if 'hidden' not in f else '', z['kind'], r[2]] += 1
        print(f'\n{os.path.basename(f)}\n\n| form | pairs | shown | other stop | no evidence | ACCEPTED |\n| --- | ---: | ---: | ---: | ---: | ---: |')
        for g, t in sorted(T.items()):
            if 'hidden' not in f or ' ' not in g: print(f'| {g} | ' + ' | '.join(str(t[x]) for x in ('all', 'shown', 'other', 'none', 'ACCEPTED')) + ' |')
        print('\nother stops:', dict(W), '\nright ones refused:', dict(+N))

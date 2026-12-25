#!/usr/bin/env python3
"""same_output.py BASE CANDIDATE [CANDIDATE ...] FILE.jsonl [...]: does a candidate judge every program as BASE does, and write the same C, byte for byte (#2517, 3)?

When it does, the results of the program are those of BASE and need not be run again. Prints what differs; exits with 1 when an accepted program is lost or a refused one is accepted."""
import collections
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
B, *C = [x for x in sys.argv[1:] if not x.endswith('.jsonl')]
bad = 0


def one(s):
    R = []
    for c in (B, *C):
        q = subprocess.run([c, '/dev/stdin'], input=s, capture_output=True, text=True)
        R.append((q.returncode, q.stdout, (re.search(r'\[([^]]+)\]', q.stderr) or [q.stderr[:60]])[0]))
    return R


for f in [x for x in sys.argv[1:] if x.endswith('.jsonl')]:
    Z = [json.loads(x) for x in open(f)]
    T = collections.Counter()
    with ThreadPoolExecutor(os.cpu_count()) as e:
        for z, (b, *R) in zip(Z, e.map(one, [z['source'] for z in Z])):
            T['accepted by the base'] += not b[0]
            for c, r in zip(C, R):
                k = 'same' if r == b else 'OTHER C' if not b[0] and not r[0] else 'LOST' if not b[0] else 'NEW' if not r[0] else f'other diagnostic {b[2]} {r[2]}'
                T[c + ': ' + k] += 1
                bad += k in ('LOST', 'NEW')
    print(os.path.basename(os.path.dirname(f)) + '/' + os.path.basename(f) if 'hidden' not in f else os.path.basename(f), len(Z), dict(T), flush=True)
sys.exit(bad > 0)

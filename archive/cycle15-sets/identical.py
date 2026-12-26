#!/usr/bin/env python3
"""identical.py BASE CANDIDATE [CANDIDATE …] PATH…: exit code, every byte of the diagnostic and every byte of the C, for each program of *.jsonl and each .nl below a directory (#2548, the line for the change that only remembers answers).

The only thing that is taken out is the hash of the compiler's own sources, which the C may carry. Prints the differences by kind, and up to 20 of the programs."""
import collections
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
C = [x for x in sys.argv[1:] if os.path.isfile(x) and os.access(x, os.X_OK) and not x.endswith('.jsonl')]
PATHS = [x for x in sys.argv[1:] if x not in C]
KINDS = ('base', 'lost', 'newly accepted', 'other code', 'other text', 'other C')


def programs(p):
    if p.endswith('.jsonl'):
        return [json.loads(x)['source'].encode() for x in open(p)]
    return [open(os.path.join(d, f), 'rb').read() for d, _, F in sorted(os.walk(p)) for f in sorted(F) if f.endswith(('.nl', '.pank'))]


def one(s):
    R = []
    for c in C:
        q = subprocess.run([c, '/dev/stdin'], input=s, capture_output=True)
        m = re.search(rb'\[([A-Z0-9-]+)\]', q.stderr)
        R.append((q.returncode, m and m[1], q.stderr, re.sub(rb'\b[0-9a-f]{40,64}\b', b'HASH', q.stdout)))
    return R


def kind(a, b):  # exit 4: CHECK accepts, and no C
    ok = lambda x: x[0] in (0, 4)
    return ('lost' if ok(a) and not ok(b) or not a[0] and b[0] else 'newly accepted' if ok(b) and not ok(a) or a[0] == 4 and not b[0] else
            'other code' if a[:2] != b[:2] else 'other text' if a[2] != b[2] else 'other C' if a[3] != b[3] else None)


D = []
print('| set | candidate | programs | accepted by the base | lost | newly accepted | other code | other text | other C |\n| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |')
with ThreadPoolExecutor(int(os.environ.get('JOBS', 4))) as e:
    for p in PATHS:
        T, P = collections.defaultdict(collections.Counter), programs(p)
        for s, (a, *R) in zip(P, e.map(one, P)):
            for c, b in zip(C[1:], R):
                T[c]['base'] += a[0] in (0, 4)
                k = kind(a, b)
                T[c][k] += 1
                if k:
                    D.append((k, c, p, a[:2], b[:2], s))
        for c in C[1:]:
            print(f"| {os.path.basename(p.rstrip('/'))} | {os.path.basename(c)} | {len(P)} | " + ' | '.join(str(T[c][x]) for x in KINDS) + ' |', flush=True)
if os.environ.get('OUT'):
    json.dump([(k, c, p, str(a), str(b), s.decode(errors='replace')) for k, c, p, a, b, s in D], open(os.environ['OUT'], 'w'))
sys.exit(any(k == 'lost' for k, *_ in D))

#!/usr/bin/env python3
"""styles.py NEWLANGC SET.jsonl [...]: is the same work judged alike however it is written (#2548)?

The programs with one `work` differ only in `place` (return, break, flag) for styles-*.jsonl, or only in `form` (the old value with a name or without) for old-*.jsonl. Each right program is checked, becomes C, and runs at -O2 and with ASan/UBSan; its asserts hold the exact values, which are the same through a work."""
import collections
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor


def one(z):
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.nl', 'w').write(z['strict'])
        for a in (['--check'], []):
            q = subprocess.run([sys.argv[1], *a, d + '/a.nl'], capture_output=True, text=True)
            if q.returncode: return ('refused ' if a else 'no C ') + (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', q.stderr[:60]])[1]
        open(d + '/a.c', 'w').write(q.stdout)
        for opt in (['-O2'], ['-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=all']):
            q = subprocess.run(['gcc-14', '-std=c17', *opt, d + '/a.c', '-o', d + '/x'], capture_output=True, text=True)
            if q.returncode: return 'C does not compile'
            if subprocess.run([d + '/x'], capture_output=True).returncode: return 'WRONG at run time'
    return 'ok'


if __name__ == '__main__':
    for f in sys.argv[2:]:
        Z = [z for z in map(json.loads, open(f)) if z['expected'] == 'safe']
        with ThreadPoolExecutor(4) as e: R = list(e.map(one, Z))
        k = 'form' if os.path.basename(f).startswith('old') else 'place'
        T, W = collections.defaultdict(collections.Counter), collections.defaultdict(set)
        for z, r in zip(Z, R): T[z['form'] if k == 'place' else z['place'], z[k]][r] += 1; W[z['work']].add(r)
        print(f'\n{os.path.basename(f)}: {len(Z)} programs, {len(W)} works, judged differently: {sum(len(v) > 1 for v in W.values())}\n\n| work | written with | programs | result |\n| --- | --- | ---: | --- |')
        for (a, b), t in sorted(T.items()): print(f'| {a} | {b} | {sum(t.values())} | ' + '; '.join(f'{r}: {n}' for r, n in t.most_common()) + ' |')

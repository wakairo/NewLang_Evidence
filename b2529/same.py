#!/usr/bin/env python3
"""same.py bin in: every version prints what the original prints."""
import os, subprocess, sys
from pathlib import Path
b, d = map(Path, sys.argv[1:]); n = bad = 0
for loc in ('C.UTF-8', 'C'):
    env = dict(os.environ, LC_ALL=loc)
    for p, argss in (('wc', (['-Lmw'], ['-lwLmc'])), ('fold', (['-w20'], ['-w1'], ['-s', '-w30'], ['-b', '-w7'], ['-c', '-w9']))):
        for f in sorted(d.iterdir()):
            if f.name in 'uam' and loc == 'C': continue
            for a in argss:
                def run(v):
                    q = subprocess.run([v, *a, f], env=env, capture_output=True); return q.returncode, q.stdout
                ref = run(b/f'{p}.orig')
                for v in sorted(b.glob(p + '.*')):
                    n += 1
                    if run(v) != ref: bad += 1; print('DIFF', loc, v.name, a, f.name) if bad < 15 else 0
print(b, n, 'runs,', bad, 'differences')

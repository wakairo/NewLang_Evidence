#!/usr/bin/env python3
"""times.py BASE CANDIDATE OUT.tsv SET.jsonl [...]: the user time of CHECK for every program of a set (#2528). Four at a time; both compilers of a program one after the other."""
import json
import os
import resource
import subprocess
import sys
from multiprocessing import Pool


def one(z):
    R = [z['id']]
    for c in sys.argv[1:3]:
        a = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
        q = subprocess.run([c, '--check', '/dev/stdin'], input=z['source'], capture_output=True, text=True)
        R += [resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime - a, q.returncode == 0]
    return R


if __name__ == '__main__':
    print('| set | programs | base: s | candidate: s | ratio | base: longest | candidate: longest | base over 1 s | candidate over 1 s |\n| --- |' + ' ---: |' * 8)
    with Pool(4) as p, open(sys.argv[3], 'w') as o:
        for f in sys.argv[4:]:
            Z = list({z['source']: {'id': str(z.get('id', i)), 'source': z['source']} for i, z in enumerate(map(json.loads, open(f)))}.values())
            n = ('hidden ' if 'hidden' in f else os.path.basename(os.path.dirname(f)) + '/') + os.path.basename(f)
            R = p.map(one, Z, 4)
            a, b = [r[1] for r in R], [r[3] for r in R]
            print(f'| {n} | {len(Z)} | {sum(a):.1f} | {sum(b):.1f} | {sum(b) / max(sum(a), .01):.2f} | {max(a):.2f} | {max(b):.2f} | {sum(x > 1 for x in a)} | {sum(x > 1 for x in b)} |', flush=True)
            for i, x, p1, y, p2 in R:
                print(n, i, f'{x:.3f}', p1, f'{y:.3f}', p2, sep='\t', file=o, flush=True)

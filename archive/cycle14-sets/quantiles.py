#!/usr/bin/env python3
"""quantiles.py BASE CANDIDATE OUT.tsv PATH [...]: the time of CHECK as median, p95 and p99, for accepted, refused and newly accepted programs apart, beside the size of the input (#2535, 3).

A PATH is a set (.jsonl with `source`) or a directory with .nl files. Every program runs REPS times (3) with each compiler in turn, two at a time; the shortest wall time counts, so the start of the process (about 1 ms) is in it.
Groups by the verdicts of both: accepted by both, refused by both, newly accepted, newly refused. The same input in two sets counts once. EVERY=4 takes a quarter, always the same one (by the hash of the text). `quantiles.py OUT.tsv` prints the tables again."""
import collections
import glob
import hashlib
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool
EVERY = int(os.environ.get('EVERY', 1))
REPS = int(os.environ.get('REPS', 3))
GROUP = {(True, True): 'accepted by both', (False, False): 'refused by both', (False, True): 'newly accepted', (True, False): 'newly refused'}


def one(z):
    name, s = z
    b, T, V = s.encode(), [9e9, 9e9], [None, None]
    for _ in range(REPS):
        for i in (0, 1):
            a = time.perf_counter()
            q = subprocess.run([sys.argv[1 + i], '--check', '/dev/stdin'], input=b, capture_output=True)
            T[i] = min(T[i], time.perf_counter() - a)
            V[i] = q.returncode == 0
    return name, len(b), s.count('\n'), *V, *T


def q(v, p): return sorted(v)[min(len(v) - 1, int(len(v) * p))]


def table(R, head, key, order=None):
    G = collections.defaultdict(list)
    for r in R: G[key(r)].append(r)
    print(f'\n| {head} | programs | base ms: median | p95 | p99 | longest | candidate ms: median | p95 | p99 | longest | total ratio | bytes: median | p95 | p99 |\n| --- |' + ' ---: |' * 13)
    for g in order or sorted(G):
        if g not in G: continue
        c = [str(len(G[g]))]
        for i in (5, 6): c += [f'{1000 * q([r[i] for r in G[g]], p):.1f}' for p in (.5, .95, .99, 1)]
        c += [f'{sum(r[6] for r in G[g]) / sum(r[5] for r in G[g]):.2f}'] + [str(q([r[1] for r in G[g]], p)) for p in (.5, .95, .99)]
        print(f'| {g} | ' + ' | '.join(c) + ' |')


def report(R):
    o = list(GROUP.values())
    table(R, 'all inputs', lambda r: GROUP[r[3], r[4]], o)
    S = sorted(r[1] for r in R)
    e = [S[len(S) * k // 5] for k in range(1, 5)]
    print('\nThe same programs by the size of the input (five groups of equal number), so that a longer program is not taken for a slower check:')
    table(R, 'verdict, bytes', lambda r: f'{o.index(GROUP[r[3], r[4]])} {GROUP[r[3], r[4]]}, ' + (lambda k: f'{([0] + e)[k]}-{(e + [S[-1]])[k]}')(sum(r[1] >= x for x in e)), None)


if __name__ == '__main__':
    if len(sys.argv) == 2:
        report([(a, int(b), int(c), d == 'True', f == 'True', float(g), float(h)) for a, b, c, d, f, g, h in (x.rstrip('\n').split('\t') for x in open(sys.argv[1]))])
        sys.exit()
    P = {}
    for f in sys.argv[4:]:
        n = 'hidden' if 'hidden' in f else os.path.basename(f.rstrip('/'))
        if os.path.isdir(f): Z = [open(x, errors='replace').read() for x in sorted(glob.glob(f + '/**/*.nl', recursive=True))]
        else: Z = [z['source'] + ('' if 'fn main(' in z['source'] else 'fn main() -> unit { unit }\n') for z in map(json.loads, open(f)) if 'source' in z]
        for s in Z:
            if int(hashlib.sha256(s.encode()).hexdigest(), 16) % EVERY == 0: P.setdefault(s, n)
    R = []
    with Pool(2) as p, open(sys.argv[3], 'w') as o:
        for r in p.imap(one, [(n, s) for s, n in P.items()], 8):
            R.append(r)
            print(*r[:5], f'{r[5]:.5f}', f'{r[6]:.5f}', sep='\t', file=o, flush=True)
    report(R)

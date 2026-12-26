#!/usr/bin/env python3
"""mutdef.py NEWLANGC SEED N SET.jsonl [...]: change one or two places of the right functions at random; run what is accepted for every argument (#2528).

Two ways: with an empty main (only the definition can refuse) and with the calls of the set. An accepted definition is run by judge7.whole for the
arguments its types allow, so a mistake that no call of main reaches is seen as well."""
import collections
import json
import os
import random
import re
import subprocess
import sys
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, H + '/../cycle11-heap-array']
import judge7 as J  # noqa: E402
import mutate6  # noqa: E402  its mutate(); it reads the same first three arguments
J.j5.DEAD = True
NL, SEED, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])


def work(a):
    k, (s, m) = a
    r, C, bad = random.Random(SEED * 1000003 + k), collections.Counter(), []
    for _ in range(N):
        try:
            t = mutate6.mutate(s + 'fn main() -> unit { unit }\n', r)
        except (IndexError, ValueError):
            continue
        f = t[:t.index('fn main')]
        if f == s:
            continue
        ok = []
        for x in (t, f + m):
            q = subprocess.run([NL, '--check', '/dev/stdin'], input=x, capture_output=True, text=True, timeout=60)
            ok.append(q.returncode == 0)
            if q.returncode < 0 or 'nternal' in q.stderr:
                bad.append(('CRASH', q.stderr[:200], x))
        C['definition ' + 'refused accepted'.split()[ok[0]] + ', called ' + 'refused accepted'.split()[ok[1]]] += 1
        if any(ok):
            try:
                E = {}
                for n in J.unit(f)[0].fns:
                    E.update(J.whole(f, n, 300)[1])
            except Exception as e:
                C['accepted, not judged: ' + type(e).__name__ + ' ' + str(e)[:25]] += 1
                continue
            C['accepted, ' + ('WRONG' if E else 'right')] += 1
            if E:
                bad.append((str(ok), str(E)[:300], f + m))
            elif not ok[0]:
                C['right, and only the calls let it pass'] += 1
            elif not ok[1]:
                C['right alone, refused when called'] += 1
    return C, bad


if __name__ == '__main__':
    L = {}
    for p in sys.argv[4:]:
        for z in map(json.loads, open(p)):
            if z['twin'] == 'ok' and z['variant'] == 'call: all lengths':
                i = z['source'].index('fn main')
                L[z['source'][:i]] = z['source'][i:]
    T, B = collections.Counter(), []
    with Pool(4) as p:
        for c, b in p.imap_unordered(work, list(enumerate(sorted(L.items()))), 2):
            T += c
            B += b
    print(len(L), 'functions')
    for k, n in T.most_common(20):
        print(f'{n:7} {k}')
    print('accepted and wrong, or crashed:', len(B))
    for x in B[:3] if not any('hidden' in p for p in sys.argv[4:]) else []:
        print(*x, sep='\n')

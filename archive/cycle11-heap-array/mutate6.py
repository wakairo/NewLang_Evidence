#!/usr/bin/env python3
"""mutate6.py NEWLANGC SEED N FILE.jsonl [...]: change one or two places of the safe HeapArray programs at random; look for accepted programs that go wrong (#2509).

judge5.py decides, on every way the allocations can fail, for the calls that main makes. So an accepted mistake that no call reaches is not seen."""
import collections
import json
import os
import random
import re
import subprocess
import sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judge5  # noqa: E402
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cycle12-copy'))
import judge6  # noqa: E402,F401  adds copy_elements to judge5

judge5.DEAD = True
NL, SEED, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])


def mutate(s, r):
    i = s.index('fn main')
    f, m = s[:i], s[i:]
    for _ in range(r.choice((1, 1, 2))):
        L = f.split('\n')
        names = sorted(set(re.findall(r'\blet (\w+) =|Some\((\w+)\)|\|(\w+)\||[(,] ?(\w+):', f)) and {y for x in re.findall(r'\blet (\w+) =|Some\((\w+)\)|\|(\w+)\||[(,] ?(\w+):', f) for y in x if y})
        k = r.random()
        body = [j for j, l in enumerate(L) if l.startswith(' ')]
        if k < .4 and names:  # one name for another
            P = [x for x in re.finditer(r'\b(%s)\b(?! ?[=:(]|\|)' % '|'.join(names), f) if f[x.start() - 4:x.start()] != 'let ']
            x = r.choice(P)
            f = f[:x.start()] + r.choice(names) + f[x.end():]
        elif k < .5:  # a line that ends in ; is dropped, repeated or moved
            j = r.choice([j for j in body if L[j].rstrip().endswith(';')] or [0])
            f = '\n'.join(L[:j] + L[j + 1:])
        elif k < .6:
            j = r.choice([j for j in body if L[j].rstrip().endswith(';')] or [0])
            f = '\n'.join(L[:j + 1] + L[j:])
        elif k < .7:
            j = r.choice([j for j in body if j + 1 < len(L)] or [0])
            L[j], L[j + 1] = L[j + 1], L[j]
            f = '\n'.join(L)
        elif k < .78:  # a release that is not there, or one more
            P = [x for x in re.finditer(r'release_heap\(\w+\)', f)]
            if P:
                x = r.choice(P)
                f = f[:x.start()] + r.choice(('unit', x[0] + '; ' + x[0])) + f[x.end():]
        elif k < .9:
            P = list(re.finditer(r'(?<= )(<|<=|>|>=|==|!=|\+|-)(?= )', f))
            if P:
                x = r.choice(P)
                f = f[:x.start()] + r.choice(('+', '-') if x[0] in '+-' else ('<', '<=', '>', '>=', '==', '!=')) + f[x.end():]
        else:
            P = list(re.finditer(r'usize\(\d+\)|len\(\w+\)', f))
            if P:
                x = r.choice(P)
                f = f[:x.start()] + r.choice([f'usize({r.choice((0, 1, 2, 3, 7))})', *(f'len({n})' for n in names)]) + f[x.end():]
    return f + m


def work(a):
    k, s = a
    r = random.Random(SEED * 1000003 + k)
    C, bad = collections.Counter(), []
    for _ in range(N):
        try:
            t = mutate(s, r)
        except IndexError:
            continue
        if t == s:
            continue
        q = subprocess.run([NL, '--check', '/dev/stdin'], input=t, capture_output=True, text=True, timeout=60)
        if q.returncode:
            if q.returncode < 0 or 'internal' in q.stderr.lower():
                bad.append(('CRASH', q.stderr[:200], t))
            if _ % 10 == 0:  # how many of the refused ones are really wrong
                try:
                    C['one refused in ten, judged ' + judge5.judge(t, 5000)['verdict']] += 1
                except Exception:
                    C['one refused in ten, not a program for the judge'] += 1
            C['refused: ' + (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', 'other'])[1]] += 1
            continue
        try:
            v = judge5.judge(t, 5000)
        except Exception as e:
            C['accepted, not judged: ' + type(e).__name__ + ' ' + str(e)[:30]] += 1
            continue
        C['accepted ' + v['verdict']] += 1
        W = [x for x in v['errors'] if x['kind'] != 'assert']  # a failed assert ends the program as the language says
        if v['verdict'] == 'unsafe':
            C['accepted unsafe: ' + ('only a failed assert' if not W else 'WRONG')] += 1
        if W:
            bad.append((W[0]['kind'], W[0]['line'], t))
    return C, bad


if __name__ == '__main__':
    L = sorted({re.sub(r' assert\(v\d.*\n', '', z['source']) for f in sys.argv[4:] for z in map(json.loads, open(f)) if z['expected'] == 'safe'})
    T, B = collections.Counter(), []
    with Pool(4) as p:
        for c, b in p.imap_unordered(work, list(enumerate(L)), 4):
            T += c
            B += b
    print(len(L), 'programs,', sum(n for k, n in T.items() if not k.startswith('one refused')), 'changed')
    for k, n in T.most_common():
        print(f'{n:7} {k}')
    print('accepted and wrong, or crashed:', len(B), collections.Counter(x[0] for x in B))
    for x in B[:4]:
        print(*x, sep='\n')

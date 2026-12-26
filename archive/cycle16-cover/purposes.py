#!/usr/bin/env python3
"""purposes.py NEWLANGC TREE SEED N: do the ordinary rules stop what the special rules of LiveTail stopped (#2476)?

Takes every .nl of TREE that uses LiveTail. `old` is the file as it stands, `new` the same with the struct declared by the program (one line in front). Both go through CHECK.
1. as they are: how the two verdicts agree;
2. N random changes of each program that is right under both: a statement left out, written twice or moved, a name put in place of another. The question is what `new` accepts and `old` refused.
Every changed program that `new` accepts becomes C and runs with ASan, UBSan and LSan, with every allocation refused in turn. A finding there is a mistake that the ordinary rules let through."""
import collections
import glob
import os
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
NL, TREE = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
WRAP = '''#include <stddef.h>
#include <stdlib.h>
#include <string.h>
static long n_; void *__real_malloc(size_t); 
void *__wrap_malloc(size_t n) { const char *f = getenv("FAIL"); if (n_++ == (f ? atol(f) : -1)) return NULL; void *p = __real_malloc(n); return p; }
__attribute__((destructor)) static void end(void) { const char *f = getenv("COUNT"); if (f) { extern int puts(const char *); char b[24]; int i = 23; b[i] = 0; long k = n_; do b[--i] = '0' + k % 10; while (k /= 10); puts(b + i); } }
'''


def declared(t):
    node = re.search(r'struct (\w+)\s*\{[^}]*Option\s*<\s*ptr\s*<', t)
    return node and f'struct LiveTail {{ owned_ptr: ptr<{node[1]}>, owned_allocation: Allocation, owned_domain: LifetimeDomain }} {t}'


def check(d, i, t):
    p = f'{d}/{i}.nl'
    open(p, 'w').write(t)
    q = subprocess.run([NL, '--check', p], capture_output=True, text=True)
    m = re.search(r'\[([A-Z0-9-]+)\]', q.stderr)
    return 'accepted' if not q.returncode else m[1] if m else f'CRASH {q.returncode}'


def run(d, i, t):
    p = f'{d}/{i}'
    open(p + '.nl', 'w').write(t)
    q = subprocess.run([NL, p + '.nl'], capture_output=True, text=True)
    if q.returncode: return 'no C'
    open(p + '.c', 'w').write(q.stdout)
    q = subprocess.run(['gcc-14', '-std=gnu17', '-O1', '-g', '-w', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', p + '.c', d + '/wrap.c', '-Wl,--wrap=malloc', '-o', p], capture_output=True, text=True)
    if q.returncode: return 'C DOES NOT COMPILE'
    r = subprocess.run([p], capture_output=True, text=True, env=dict(os.environ, COUNT='1'), timeout=60)
    out = [r]
    n = int((r.stdout.split() or ['0'])[-1]) if r.stdout.strip() else 4
    out += [subprocess.run([p], capture_output=True, text=True, env=dict(os.environ, FAIL=str(k)), timeout=60) for k in range(n)]
    os.unlink(p)
    for r in out:
        if 'Sanitizer' in r.stderr or 'runtime error' in r.stderr: return 'WRONG ' + re.search(r'(Sanitizer: \S+|runtime error.*)', r.stderr)[1]
    return 'stops at an assert' if any(r.returncode for r in out) else 'clean'


def pieces(t):
    """offsets of statements `…;` inside a block, on whatever line they stand"""
    r, stack, start = [], [], 0
    for i, c in enumerate(t):
        if c in '{(': stack.append((c, start)); start = i + 1
        elif c in '})':
            if stack: start = stack.pop()[1]
            if c == '}' and stack and t[start:i].lstrip()[:3] not in ('let',) and t[i + 1:i + 2] not in (';', ' '): start = i + 1
        elif c == ';' and stack and stack[-1][0] == '{': r.append((start, i + 1)); start = i + 1
    return [(a, b) for a, b in r if 'struct' not in t[a:b]]


def change(t, rnd):
    S = pieces(t); k = rnd.randrange(4)
    if not S: return None
    a, b = rnd.choice(S)
    if k == 0: return t[:a] + t[b:]
    if k == 1: return t[:b] + t[a:b] + t[b:]
    if k == 2:
        c, e = rnd.choice(S)
        if c >= b: return t[:a] + t[b:e] + t[a:b] + t[e:]
        return None
    names = sorted(set(re.findall(r'\blet (\w+) =|\|(\w+)\||Some\((\w+)\)|(?<=[ {,(])(\w+):', t)))
    names = sorted({x for n in names for x in n if x})
    at = [m for m in re.finditer(r'\b\w+\b', t) if m[0] in names]
    if len(names) < 2: return None
    m = rnd.choice(at)
    return t[:m.start()] + rnd.choice([n for n in names if n != m[0]]) + t[m.end():]


def main():
    seed, N = int(sys.argv[3]), int(sys.argv[4])
    P = {}
    for p in sorted(glob.glob(TREE + '/**/*.nl', recursive=True)):
        t = open(p, errors='replace').read()
        if re.search(r'\bLiveTail\b', t) and not re.search(r'struct\s+LiveTail', t) and '/b/' not in p: P.setdefault(t, os.path.relpath(p, TREE))
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(3) as ex:
        open(d + '/wrap.c', 'w').write(WRAP)

        def both(a):
            i, t = a; n = declared(t)
            if not n: return 'no node type', '-', ''
            o, w = check(d, f'{i}o', t), check(d, f'{i}n', n)
            return o, w, run(d, f'{i}r', n) if w == 'accepted' else ''
        L = list(P)
        V = list(ex.map(both, enumerate(L)))
        ok = lambda v: 'accepted' if v == 'accepted' else 'refused'  # noqa: E731
        print(f'{len(L)} different programs with LiveTail\n\n| old | new | runs | programs |\n| --- | --- | --- | ---: |')
        for k, n in collections.Counter((ok(a), ok(b), c) for a, b, c in V).most_common(): print('| ' + ' | '.join(map(str, (*k, n))) + ' |')
        for t, (a, b, c) in zip(L, V):
            if ok(a) != ok(b) or 'WRONG' in c: print(f'- {P[t]}: old {a}, new {b} {c}')
        rnd = random.Random(seed); M = {}
        for t, (a, b, c) in zip(L, V):
            if a == b == 'accepted':
                for _ in range(N):
                    x = change(t, rnd)
                    if x and x != t: M[x] = P[t]
        M = {x: p for x, p in M.items()}
        W = list(ex.map(both, ((f'm{i}', x) for i, x in enumerate(M))))
        print(f'\n{len(M)} changed programs, from {sum(a == b == "accepted" for a, b, _ in V)}\n\n| old | new | runs | programs |\n| --- | --- | --- | ---: |')
        for k, n in collections.Counter((ok(a), ok(b), c) for a, b, c in W).most_common(): print('| ' + ' | '.join(map(str, (*k, n))) + ' |')
        print('\nrefused by the old rules, accepted by the new: ' + str(collections.Counter(a for a, b, c in W if ok(a) != 'accepted' and b == 'accepted').most_common()))
        out = os.environ.get('OUT')
        if out:
            import json
            json.dump([(P2, x, *v) for (x, P2), v in zip(M.items(), W)], open(out, 'w'))


main()

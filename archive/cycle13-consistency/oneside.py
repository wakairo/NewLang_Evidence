#!/usr/bin/env python3
"""oneside.py SET.jsonl [...]: how many right functions have an `if` whose condition always gives the same answer (#2528)?

Every function without main is run by judge7 for the arguments of its small domain. An `if` that is reached and never goes to one of its sides is counted.
The domain is small, so the count is an upper bound: a value outside it may reach the other side. Constants in the source, and their neighbours, join the domain and the lengths of the ranges."""
import collections
import itertools
import json
import os
import random
import re
import sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judge7 as J  # noqa: E402
SEEN, _ex, SCALAR, LONG, _domain = collections.defaultdict(set), J.Run.ex, dict(J.SCALAR), [], J.domain


def ex(s, e, env):
    if e[0] == 'if':
        c = s.ex(e[2], env)
        SEEN[tuple(e[1])].add(bool(c))
        return s.block(e[3] if c else e[4], env)
    return _ex(s, e, env)


def domain(t):  # with ranges as long as the constants of the source
    return list(_domain(t)) + ([('span', w, 0, n) for n in LONG for w in J.words(t[2], n)[:2]] if t[0] == 'span' else [])


J.Run.ex, J.domain = ex, domain


def one(f):
    SEEN.clear()
    k = {int(x) + d for x in re.findall(r'\b\d+\b', f) for d in (-1, 0, 1)}
    LONG[:] = [x for x in sorted(k) if 5 < x < 300]
    for t in ('u8', 'usize'):
        J.SCALAR[t] = tuple(sorted({*SCALAR[t], *(x for x in k if 0 <= x < 1 << J.j5.INT[t])}))
    try:
        u = J.unit(f)[0]
        for n in u.fns:
            D = [J.domain(t) for _, t in u.fns[n][0]]
            size = 1
            for d in D:
                size *= len(d)
            r = random.Random(1)
            for a in itertools.product(*D) if size <= 3000 else ([r.choice(d) for d in D] for _ in range(3000)):
                try:
                    J.one(u, n, a)
                except J.Bad:
                    pass
    except Exception as e:
        return 'not run: ' + type(e).__name__, []
    L = [p for p, v in SEEN.items() if len(v) == 1]
    return ('no if' if not SEEN else 'an if that goes one way' if L else 'every if goes both ways'), L


if __name__ == '__main__':
    for p in sys.argv[1:]:
        S = sorted({z['source'].split('fn main')[0] for z in map(json.loads, open(p)) if (z.get('twin') or z.get('expected')) in ('safe', 'ok')})
        with Pool(2) as w:
            R = w.map(one, S, 8)
        print(os.path.basename(os.path.dirname(p)) if 'hidden' not in p else '', os.path.basename(p), len(S), dict(collections.Counter(r[0] for r in R)), flush=True)
        if 'hidden' not in p:
            T = collections.Counter(s.split('\n')[a - 1].strip()[:110] for s, (_, L) in zip(S, R) for a in {p[0] for p in L})
            for x, n in T.most_common(12):
                print('   ', n, x)

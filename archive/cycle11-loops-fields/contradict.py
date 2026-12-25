#!/usr/bin/env python3
"""contradict.py SEED COUNT NEWLANGC [NEWLANGC ...]: facts that may contradict each other, before one arithmetic operation (#2509, PR 2512).

A random function of two u8 values: asserts, early returns, nested and joined ifs over a few constants, then one operation. No call, so
nothing but the definition can refuse it. The truth is found by running all 65,536 pairs of values. An operation that some pair reaches
and overflows must be refused. The safe programs are split by whether any pair reaches the operation at all."""
import collections
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

X, Y = np.meshgrid(np.arange(256), np.arange(256))
CMP = {'<': np.less, '<=': np.less_equal, '>': np.greater, '>=': np.greater_equal, '==': np.equal, '!=': np.not_equal}


def term(r, names):
    k = r.random()
    return r.choice(names) if k < .5 else 'u8(%d)' % r.choice((3, 5, 8, 9))


def value(t):
    return {'x': X, 'y': Y, 'p@a': X, 'p@b': Y}.get(t) if t[:2] != 'u8' else np.full(X.shape, int(t[3:-1]))


def cond(r, names):
    a = r.choice(names)
    b = a
    while b == a or value(a) is value(b):
        b = term(r, names)
    if r.random() < .3:
        a, b = b, a
    o = r.choice(tuple(CMP))
    return f'({a} {o} {b})', CMP[o](value(a), value(b))


def build(r, names, live, depth):
    """Text, and the set of values that reach the operation or its overflow."""
    k = r.random()
    if depth == 0:
        a, b, o = r.choice(names), term(r, names), r.choice('+-')
        a = r.choice((a, 'u8(250)', 'u8(8)'))
        if r.random() < .5:
            a, b = b, a
        v = value(a) + value(b) if o == '+' else value(a) - value(b)
        return f'{a} {o} {b}', live, live & ((v < 0) | (v > 255))
    c, m = cond(r, names)
    if k < .25:
        s, l, b = build(r, names, live & m, depth - 1)
        return f'assert{c}; {s}', l, b
    if k < .4:
        s, l, b = build(r, names, live & ~m, depth - 1)
        return f'if {c} {{ return u8(0); }} else {{ unit }}; {s}', l, b
    if k < .55:
        d, e = cond(r, names), cond(r, names)
        s, l, b = build(r, names, live & np.where(m, d[1], e[1]), depth - 1)
        return f'if {c} {{ assert{d[0]} }} else {{ assert{e[0]} }}; {s}', l, b
    if k < .78:
        s, l, b = build(r, names, live & m, depth - 1)
        return f'if {c} {{ {s} }} else {{ u8(0) }}', l, b
    s, l, b = build(r, names, live & ~m, depth - 1)
    return f'if {c} {{ u8(0) }} else {{ {s} }}', l, b


def one(i):
    r = random.Random(SEED * 1000003 + i)
    field = r.random() < .5
    s, l, b = build(r, ('p@a', 'p@b') if field else ('x', 'y'), np.ones(X.shape, bool), r.randint(2, 5))
    t = ('struct P { a: u8, b: u8 }\nfn f(p: P)' if field else 'fn f(x: u8, y: u8)') + f' -> u8 {{ {s} }}\nfn main() -> unit {{ unit }}\n'
    kind = 'unsafe' if b.any() else 'safe, reached' if l.any() else 'safe, never reached'
    R = []
    for c in C:
        q = subprocess.run([c, '--check', '/dev/stdin'], input=t, capture_output=True, text=True)
        R.append('accepted' if q.returncode == 0 else 'refused' if 'error(precision)' in q.stderr else 'other: ' + q.stderr[q.stderr.find('['):].split(']')[0][1:])
    return kind, R, t


SEED, N, C = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]
with ThreadPoolExecutor(4) as e:
    Z = list(e.map(one, range(N)))
bad = 0
for j, c in enumerate(C):
    T = collections.Counter((k, R[j]) for k, R, _ in Z)
    print(c)
    for k, n in sorted(T.items()):
        print('  ', *k, n, sep=' | ')
    W = [t for k, R, t in Z if k == 'unsafe' and R[j] == 'accepted']
    bad += len(W)
    print(*W[:3], sep='\n')
for j in range(1, len(C)):
    print(C[0], 'accepts,', C[j], 'refuses:', sum(R[0] == 'accepted' != R[j] for _, R, _ in Z), *[t for _, R, t in Z if R[0] == 'accepted' != R[j]][:2])
sys.exit(bad > 0)

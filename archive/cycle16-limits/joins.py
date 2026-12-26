#!/usr/bin/env python3
"""joins.py BASE CAND N SEED: random functions whose values pass through arms, divisions and remainders (#2554).

noise.py has only chains of comparisons, and missed that PR 2565 at e72a2447 refused right functions of this shape.
Every operation is run in Python over the small and the extreme values of u8, so an accepted function with an operation out of
range is a false acceptance, whatever the base says. Prints the changes of the answer; the changed programs go to joins-changed.json."""
import collections
import json
import os
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
V = [*range(10), 16, 100, 127, 128, 200, 250, 253, 254, 255]


class Bad(Exception): pass


def ck(v):
    if not 0 <= v <= 255: raise Bad
    return v


def dv(a, b, rem):
    if b == 0: raise Bad
    return a % b if rem else a // b


class Make:
    def __init__(s, r): s.r, s.n = r, 0

    def new(s, p): s.n += 1; return f'{p}{s.n}'

    def cond(s, E):
        a, o, b = s.r.choice(E), s.r.choice(('<', '<=', '==', '!=', '<', '<=')), s.r.choice(E + ['#'])
        k = s.r.choice((0, 1, 2, 3, 8, 200))
        return (f'{a} {o} u8({k})', f'{a} {o} {k}') if b in ('#', a) else (f'{a} {o} {b}', f'{a} {o} {b}')

    def value(s, E, d):  # the text of Pank, the lines of Python that set `out`
        k, a, b, c = s.r.random(), s.r.choice(E), s.r.choice(E), s.r.choice((1, 2, 3, 4, 7, 8, 16))
        if k < .10: c = s.r.choice((0, 1, 2, 5)); return f'u8({c})', str(c)
        if k < .20: return a, a
        if k < .38: return f'{a} / u8({c})', f'dv({a}, {c}, 0)'
        if k < .52: return f'{a} % u8({c})', f'dv({a}, {c}, 1)'
        if k < .56: p, q = s.r.randrange(4), c; return f'u8({p}) / u8({q})', f'dv({p}, {q}, 0)'
        if d and k < .90:
            t, u = s.cond(E); x, px = s.value(E, d - 1); y, py = s.value(E, d - 1)
            return f'if ({t}) {{ {x} }} else {{ {y} }}', f'({px} if {u} else {py})'
        if k < .96: return f'if ({b} <= {a}) {{ {a} - {b} }} else {{ u8(0) }}', f'(ck({a} - {b}) if {b} <= {a} else 0)'
        return f'if ({a} < u8(255)) {{ {a} + u8(1) }} else {{ {a} }}', f'(ck({a} + 1) if {a} < 255 else {a})'

    def op(s, E):
        a, b, c = s.r.choice(E), s.r.choice(E), s.r.choice((1, 2, 3, 8, 55, 128))
        return s.r.choice(((f'{a} - {b}', f'ck({a} - {b})'), (f'{a} + {b}', f'ck({a} + {b})'), (f'{a} + u8({c})', f'ck({a} + {c})'), (f'u8({c}) - {a}', f'ck({c} - {a})'), (f'{a} / {b}', f'dv({a}, {b}, 0)')))

    def body(s, E, d, ind):
        E, L, P = list(E), [], []
        for _ in range(s.r.choice((1, 2, 2, 3))):
            v = s.new('v'); t, p = s.value(E, 2); L.append(f'let {v} = {t};'); P.append(f'{ind}hit({v!r}); {v} = {p}'); E.append(v)
        for _ in range(s.r.choice((0, 1, 1, 2))):
            t, u = s.cond(E); x, px = s.op(E); z = s.new('z')
            if d and s.r.random() < .5:
                Li, Pi = s.body(E, d - 1, ind + ' '); L.append(f'if ({t}) {{ {Li} unit }} else {{ unit }};'); P += [f'{ind}if {u}:', *Pi]
            else: L.append(f'if ({t}) {{ let {z} = {x}; unit }} else {{ unit }};'); P += [f'{ind}if {u}: hit({z!r}); {px}']
        if s.r.random() < .5: x, px = s.op(E); w = s.new('w'); L.append(f'let {w} = {x};'); P.append(f'{ind}hit({w!r}); {px}')
        return ' '.join(L), P or [ind + 'pass']


def make(seed):
    r = random.Random(seed); m = Make(r); A, G = [], []
    for _ in range(r.choice((0, 1, 1, 2))):
        t, u = m.cond(['x', 'y']); A.append(f'assert({t});'); G.append(f' if not ({u}): return')
    L, P = m.body(['x', 'y'], 2, ' ')
    H = set(); env = {'ck': ck, 'dv': dv, 'hit': H.add}; exec('def f(x, y):\n' + '\n'.join(G + P), env)
    good = True
    try:
        for x in V:
            for y in V: env['f'](x, y)
    except Bad: good = False
    return f'fn f(x: u8, y: u8) -> u8 {{ {" ".join(A)} {L} u8(0) }}\nfn main() -> unit {{ unit }}\n', good, H


def ask(a):
    nl, t = a
    with tempfile.NamedTemporaryFile('w', suffix='.nl') as f:
        f.write(t); f.flush(); q = subprocess.run([nl, '--check', f.name], capture_output=True, text=True)
    if not q.returncode: return 'accepted', 0
    at = re.search(r':1:(\d+)', q.stderr)
    return (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', f'CRASH {q.returncode}'])[1], int(at[1]) if at else 0


def main():
    n, seed = int(sys.argv[3]), int(sys.argv[4]); T = [make(f'{seed}/{i}') for i in range(n)]
    with ThreadPoolExecutor(3) as ex: B, C = ([*ex.map(ask, ((os.path.abspath(c), t) for t, *_ in T))] for c in sys.argv[1:3])
    lost = [(c, re.findall(r'let (\w+) =', t[:at])[-1], H, t) for (b, _), (c, at), (t, _, H) in zip(B, C, T) if b == 'accepted' != c]
    B, C = [b for b, _ in B], [c for c, _ in C]
    ok = lambda R: sum(a == 'accepted' for a in R)
    print(f'{n} functions, {sum(g for _, g, _ in T)} with no operation out of range on the values tried; accepted by the base {ok(B)}, by the candidate {ok(C)}')
    print('lost', sum(b == 'accepted' != c for b, c in zip(B, C)), 'newly accepted', sum(c == 'accepted' != b for b, c in zip(B, C)))
    for name, R in ('base', B), ('candidate', C): print(name, 'false acceptances', sum(a == 'accepted' and not g for a, (_, g, _) in zip(R, T)), collections.Counter(R).most_common(8))
    print('other diagnostics', collections.Counter((b, c) for b, c in zip(B, C) if b != c and 'accepted' not in (b, c)).most_common(8))
    # the statement of the refused operation: was it entered with any of the values tried (an inner arm of it may still not be)?
    print('lost, and the refused statement runs:', sum(s in H for _, s, H, _ in lost)); [print(c, s, t) for c, s, H, t in lost if s in H]
    json.dump([(b, c, g, t) for b, c, (t, g, _) in zip(B, C, T) if b != c], open('joins-changed.json', 'w'))


if __name__ == '__main__': main()

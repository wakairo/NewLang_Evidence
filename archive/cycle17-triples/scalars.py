#!/usr/bin/env python3
"""scalars.py BASE CAND: the operators and the facts that PR 2566 adds, against every value (#2557).

facts   a comparison of two i8 values (or a shift, a modular minus, a conversion) and then one operation. Every value is tried in
        Python: a program accepted though some value fails is a false acceptance.
values  << and >> for every width and count, minus of mN, usize <-> mN: the answers of the C, with GCC -O2 and with the sanitizers.
names   every reserved spelling of 21.8 in every place that binds a name, and as a label, where it is allowed."""
import collections
import itertools
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
M = 'fn main() -> unit { unit }\n'
OP = {'<': lambda a, b: a < b, '<=': lambda a, b: a <= b, '>': lambda a, b: a > b, '>=': lambda a, b: a >= b, '==': lambda a, b: a == b, '!=': lambda a, b: a != b}
AR = {'+': lambda a, b: a + b, '-': lambda a, b: a - b, '*': lambda a, b: a * b, '/': lambda a, b: a // b if b else 999}
S = range(-128, 128)
SMALL = [-128, -127, -126, -100, -5, -3, -2, -1, 0, 1, 2, 3, 5, 99, 100, 125, 126, 127]


def facts():
    ok = lambda v: -128 <= v <= 127
    for o1, (o2, k), (o3, c), who in itertools.product(OP, [('<', 5), ('>', -5), ('<=', 126), ('>=', -127), ('==', 3), ('!=', 127), ('!=', -128)], [('+', 1), ('-', 1), ('+', -1), ('+', 122), ('-', 123), ('*', 2)], 'ab'):
        t = f'fn f(a: i8, b: i8) -> i8 {{ if (b {o2} i8({k})) {{ if (a {o1} b) {{ {who} {o3} i8({c}) }} else {{ i8(0) }} }} else {{ i8(0) }} }}\n'
        good = all(ok(AR[o3](a if who == 'a' else b, c)) for a in SMALL for b in SMALL if OP[o2](b, k) and OP[o1](a, b))
        if good != all(ok(AR[o3](a if who == 'a' else b, c)) for a in S for b in S if OP[o2](b, k) and OP[o1](a, b)): raise SystemExit('SMALL is too small')
        yield t, good
    for g, k, sh, (o, c) in itertools.product([1, 2, 5, 16, 33, 64, 129, 255], range(9), ['<<', '>>'], [('+', 1), ('+', 128), ('+', 200), ('-', 1), ('*', 2), ('*', 3)]):
        t = f'fn f(x: u8) -> u8 {{ if (x < u8({g})) {{ let y = x {sh} usize({k}); y {o} u8({c}) }} else {{ u8(0) }} }}\n'
        yield t, k < 8 and all(0 <= AR[o]((x << k) & 255 if sh == '<<' else x >> k, c) <= 255 for x in range(g))
    for g, neg, (o, c) in itertools.product([1, 2, 5, 128, 255, 256, 257], (0, 1), [('+', 1), ('-', 1), ('u8', 0), ('m8', 0), ('at', 5), ('at', 256)]):
        t = f'fn f(n: usize) -> usize {{ if (n < usize({g})) {{ let m = m8(n); let k = {"-m" if neg else "m"}; let y = usize(k); '
        y = lambda n: -n % 256 if neg else n
        if o in '+-': t += f'y {o} usize({c})'; fine = all(AR[o](y(n), c) >= 0 for n in range(min(g, 256)))
        elif o == 'at': t += f'let a = usize({c}) - y; a'; fine = all(c - y(n) >= 0 for n in range(min(g, 256)))
        else: t += f'let z = {o}(y); y'; fine = True
        yield t + ' } else { usize(0) } }\n', fine and g <= 256
    for w, g in itertools.product((8, 16, 32), (0, 1, 2)):  # the bound of the count itself
        yield f'fn f(x: u{w}, n: usize) -> u{w} {{ if (n < usize({w + g - 1})) {{ x << n }} else {{ x }} }}\n', g <= 1


def ask(a):
    nl, t = a
    with tempfile.NamedTemporaryFile('w', suffix='.nl') as f:
        f.write(t); f.flush(); q = subprocess.run([nl, f.name], capture_output=True, text=True)
    return 'accepted' if not q.returncode else (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', 'CRASH'])[1] + (' no C' if q.returncode == 4 else '')


def values(nl):
    F, C = [], []
    for w in (8, 16, 32, 64):
        for s, n in (('<<', 'l'), ('>>', 'r')):
            F.append(f'fn {n}{w}(x: u{w}, n: usize) -> u{w} {{ if (n < usize({w})) {{ x {s} n }} else {{ x }} }}')
            for x in (0, 1, 2 ** w - 1, 2 ** (w - 1), 0xA5A5A5A5A5A5A5A5 % 2 ** w):
                for k in ([*range(w)] if w == 8 else [0, 1, w // 2, w - 1]): C.append(f'let v{len(C)} = {n}{w}(u{w}({x}), usize({k})); assert(v{len(C)} == u{w}({(x << k) % 2 ** w if n == "l" else x >> k}));')
        F.append(f'fn neg{w}(x: m{w}) -> m{w} {{ -x }}'); F.append(f'fn go{w}(n: usize) -> usize {{ if (n < usize({min(2 ** w, 2 ** 63)})) {{ let m = m{w}(n); let k = -m; let j = -k; usize(j) }} else {{ usize(7) }} }}')
        for x in (0, 1, 2 ** w - 1, 2 ** (w - 1), 5): C.append(f'let v{len(C)} = neg{w}(m{w}({x})); assert(v{len(C)} == m{w}({-x % 2 ** w}));')
        for x in (0, 1, 2 ** w - 1, 5): C.append(f'let v{len(C)} = go{w}(usize({x})); assert(v{len(C)} == usize({x if x < min(2 ** w, 2 ** 63) else 7}));')
    R = collections.Counter()
    for i in range(0, len(C), 40):
        with tempfile.TemporaryDirectory() as d:
            open(d + '/a.nl', 'w').write('\n'.join(F) + '\nfn main() -> unit { ' + ' '.join(C[i:i + 40]) + ' unit }\n')
            q = subprocess.run([nl, d + '/a.nl'], capture_output=True, text=True); n = len(C[i:i + 40])
            if q.returncode: R['refused: ' + q.stderr.split('\n')[0][-110:]] += n; continue
            open(d + '/a.c', 'w').write(q.stdout)
            for cc in (['gcc', '-O2'], ['gcc', '-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=all'], ['clang', '-O2']):
                g = subprocess.run([*cc, '-std=c17', '-Wall', '-Wextra', '-Werror', d + '/a.c', '-o', d + '/a'], capture_output=True, text=True)
                x = subprocess.run([d + '/a'], capture_output=True, text=True) if not g.returncode else g
                R[cc[0] + (' right' if not x.returncode and not x.stderr else ' WRONG ' + x.stderr[:150])] += n
    return R


WORDS = 'unit true false i8 i16 i32 i64 u8 u16 u32 u64 m8 m16 m32 m64 usize byte'.split()
PLACES = {
    'function': 'fn {w}(a: u8) -> u8 {{ a }}\n', 'parameter': 'fn f({w}: u8) -> u8 {{ u8(1) }}\n',
    'let': 'fn f(a: u8) -> u8 {{ let {w} = a; a }}\n', 'loop parameter': 'fn f(a: u8) -> u8 {{ loop ({w} = a) {{ break a; }} }}\n',
    'loan': 'fn f(a: u8) -> u8 {{ let b = a; loan_read(b) {{ |{w}| u8(1) }} }}\n',
    'field: receiver': 'struct S {{ q: u8 }}\nfn f(s: S) -> u8 {{ let S {{ q: {w} }} = s; u8(1) }}\n',
    'field taken by its own name': 'struct S {{ {w}: u8 }}\nfn f(s: S) -> u8 {{ let S {{ {w} }} = s; u8(1) }}\n',
    'payload': 'fn f(s: Option<u8>) -> u8 {{ match s {{ None => {{ u8(0) }}, Some({w}) => {{ u8(1) }}, }} }}\n',
    'LABEL of a field': 'struct S {{ {w}: u8 }}\nfn f(s: S) -> u8 {{ s@{w} }}\n', 'LABEL of a field, renamed': 'struct S {{ {w}: u8 }}\nfn f(s: S) -> u8 {{ let S {{ {w}: z }} = s; z }}\n',
    'LABEL of a variant': 'sum S {{ {w}(u8), Other }}\nfn f(a: u8) -> S {{ S::{w}(a) }}\n'}


def main():
    F = list(facts())
    for nl in sys.argv[1:]:
        print('\n##', os.path.basename(nl))
        with ThreadPoolExecutor(3) as ex: R = list(ex.map(ask, ((nl, t + M) for t, _ in F)))
        for g in (True, False): print('facts,', 'no value fails' if g else 'some value fails', collections.Counter(r for r, (_, x) in zip(R, F) if x == g).most_common(9))
        print('FALSE ACCEPTANCES', [t for r, (t, g) in zip(R, F) if not g and r.startswith('accepted')][:5]); print('values', dict(values(nl)))
        for p, t in PLACES.items():
            one = {w: ask((nl, t.format(w=w) + M)) for w in WORDS + ['u9', 'bytes']}
            print(f'names, {p}:', dict(collections.Counter(v for w, v in one.items() if w in WORDS)), '; accepted:', [w for w in WORDS if one[w] == 'accepted'], '; other names:', one['u9'], one['bytes'])


if __name__ == '__main__': main()

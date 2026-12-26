#!/usr/bin/env python3
"""arms.py NEWLANGC …: does a value that is built from an expression become C in every place (#2558)?

The whole product of what is built (struct, Option, sum of the program, a call), the expression inside, and where the value stands. Every program is right: it must be accepted, become C, and give the exact value (an assert that the program holds).
Counts per compiler; `CHECK only` is a program that CHECK accepts and that gets no C."""
import collections
import itertools
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
BUILD = {  # declaration, type, value with the expression E, value of the other arm, the number inside
    'struct': ('struct R { a: K, b: K }\n', 'R', 'R { a: E, b: K(1) }', 'R { a: K(2), b: K(3) }', 'r@a'),
    'struct of one field': ('struct R { a: K }\n', 'R', 'R { a: E }', 'R { a: K(2) }', 'r@a'),
    'Option': ('', 'Option<K>', 'Option<K>::Some(E)', 'Option<K>::None', 'match r { Some(p) => { p }, None => { K(99) }, }'),
    'sum': ('sum R { Yes(K), No }\n', 'R', 'R::Yes(E)', 'R::No', 'match r { Yes(p) => { p }, No => { K(99) }, }'),
    'a number': ('', 'K', 'E', 'K(2)', 'r')}
INSIDE = {  # x is of type X and holds 1; helper, expression, value
    'x': ('', 'x', 1), 'literal': ('', 'K(7)', 7), 'conversion': ('', 'K(x)', 1), 'call': ('fn g(x: X) -> K { K(x) }\n', 'g(x)', 1),
    'call without argument': ('fn g() -> K { K(5) }\n', 'g()', 5), 'sum of two': ('', 'k + K(1)', 4), 'field': ('struct F { c: K, d: u8 }\n', 'f@c', 6),
    'read through a ref': ('', 'loan_read(k) { |z| read(z) }', 3), 'block': ('', '{ let y = K(x); y }', 1), 'if': ('', 'if (x < X(9)) { K(4) } else { K(8) }', 4)}
PLACE = {
    'tail': 'V', 'let': 'let v = V; v', 'if arm': 'if (x < X(9)) { V } else { O }', 'else arm': 'if (x > X(9)) { O } else { V }', 'match arm': 'let o = Option<X>::Some(x); match o { Some(w) => { V }, None => { O }, }',
    'return in an arm': 'if (x < X(9)) { return V; } else { return O; }', 'early return': 'if (x < X(9)) { return V; } else { unit }; O', 'value of break': 'loop (i = usize(0)) { if (i < usize(2)) { continue(i + usize(1)); } else { break V; } }'}
KINDS = (('u8', 'usize'), ('u32', 'usize'), ('u8', 'u32'), ('u32', 'u64'), ('usize', 'usize'))


def programs():
    for (b, (d, t, v, other, see)), (i, (h, e, n)), (p, body), (X, K) in itertools.product(BUILD.items(), INSIDE.items(), PLACE.items(), KINDS):
        if (i == 'x') != (X == K) or X == K and i != 'x': continue
        s = d + h + 'fn f(x: X) -> ' + t + ' {\n let k = K(3);\n' + (' let f = F { c: K(6), d: u8(0) };\n' if i == 'field' else '') + ' ' + body.replace('V', v.replace('E', e)).replace('O;', other + ';').replace('{ O }', '{ ' + other + ' }')
        s = re.sub(r'; O$', '; ' + other, s) + ' }\nfn main() -> unit { let r = f(X(1)); let q = ' + see + f'; assert(q == K({n})); unit }}\n'
        s = re.sub(r'\bX\b', X, re.sub(r'\bK\b', K, s))
        yield (b, i, p, f'{X} to {K}'), s


def one(a):
    k, s = a
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.nl', 'w').write(s)
        q = subprocess.run([C, d + '/a.nl'], capture_output=True, text=True)
        if q.returncode: return k, 'CHECK only' if q.returncode == 4 else 'refused ' + (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', 'CRASH'])[1], s
        open(d + '/a.c', 'w').write(q.stdout)
        q = subprocess.run(['gcc-14', '-std=c17', '-O1', d + '/a.c', '-o', d + '/a'], capture_output=True)
        return k, 'C does not compile' if q.returncode else 'right value' if not subprocess.run([d + '/a'], capture_output=True).returncode else 'WRONG VALUE', s


if __name__ == '__main__':
    P = list(programs())
    for C in sys.argv[1:]:
        with ThreadPoolExecutor(int(os.environ.get('JOBS', 4))) as e: R = list(e.map(one, P))
        print(f'\n{os.path.basename(C)}: {len(P)} programs', dict(collections.Counter(r for _, r, _ in R)))
        H = sorted({r for _, r, _ in R}, key=lambda x: (x != 'right value', x))
        for at, h in enumerate(('what is built', 'inside', 'where', 'x to')):
            T = collections.defaultdict(collections.Counter)
            for k, r, _ in R: T[k[at]][r] += 1
            print(f'\n| {h} | ' + ' | '.join(H) + ' |\n| --- |' + ' ---: |' * len(H))
            for x in T: print(f'| {x} | ' + ' | '.join(str(T[x][y]) for y in H) + ' |')
        if os.environ.get('SHOW'):
            seen = set()
            for k, r, s in R:
                if r not in seen and r != 'right value': seen.add(r); print('\n' + r, k, '\n' + s)

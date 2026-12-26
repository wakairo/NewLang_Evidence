#!/usr/bin/env python3
"""opaque.py NEWLANGC [--cc gcc-14,clang] [--list]: units with opaque types of C, built with both C compilers and run (#2548, #2543 A).

The whole product of: what is done with the ref (USE), read or write, the spelling of the type, the other type of the unit (OTHER), and whether the unit has a main.
Every right unit must be accepted, become C, compile, and print what the C side computes. Its wrong twin hands on a ref of the other type, or a read ref where write is needed, and must be refused by CHECK."""
import collections
import glob
import itertools
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
USE = {  # declarations, body of f; c1(A, u8) -> u8 is C, S the type of the ref
    'only received': ('', 'x'),
    'relayed': ('fn g(l: S, x: u8) -> u8 { x }\n', 'g(a, x)'),
    'relayed twice': ('fn h(l: S, x: u8) -> u8 { x }\nfn g(l: S, x: u8) -> u8 { h(l, x) }\n', 'g(a, x)'),
    'declared, not called': ('C1', 'x'),
    'called by a function nobody calls': ('C1fn g(l: S, x: u8) -> u8 { c1(l, x) }\n', 'x'),
    'given to C': ('C1', 'c1(a, x)'),
    'given to C through a function': ('C1fn g(l: S, x: u8) -> u8 { c1(l, x) }\n', 'g(a, x)'),
    'given to C in one arm': ('C1', 'if (x < u8(100)) { c1(a, x) } else { x }'),
    'given to C in a loop': ('C1', 'loop (i = usize(0), v = x) { if (i < usize(3)) { let k = c1(a, v); continue(i + usize(1), k); } else { break v; } }')}
CALLS = {'given to C': 1, 'given to C through a function': 1, 'given to C in one arm': 1, 'given to C in a loop': 3}
OTHER = ('none', 'declared only', 'received', 'given to C', 'comes first')
SPELL = {'typedef': ('extern(c) type {};\n', 'typedef struct {0}_s {{ int n; }} {0};\n', '{}'), 'struct': ('extern(c, struct {0}_s) type {0};\n', 'struct {0}_s {{ int n; }};\n', 'struct {}_s')}


def unit(use, mode, spell, other, main, wrong=False):
    decl, body = USE[use]
    ext, head, ctype = SPELL[spell]
    two = other != 'none'
    c1 = f'unchecked extern(c) fn c1(l: ref<{mode},A>, x: u8) -> u8;\n'
    D = decl.replace('C1', c1).replace('S', f'ref<{mode},A>')
    T = [ext.format('A')] + ([ext.format('B')] if two else [])
    if other == 'comes first': T.reverse()
    o = ''.join(T) + D
    par = [f'nonnull a: ref<{mode},A>'] + (['nonnull b: ref<write,B>'] if other in ('received', 'given to C', 'comes first') else [])
    if other == 'given to C': o += 'unchecked extern(c) fn c2(l: ref<write,B>) -> u8;\n'; body = f'let y = c2(b);\n {body}'
    if wrong == 'other type': body = re.sub(r'\b(c1|g)\(a,', r'\1(b,', body)
    if wrong == 'read': o = o.replace(f'ref<{mode},A>', 'ref<write,A>'); par[0] = 'nonnull a: ref<read,A>'
    if other == 'comes first': par.reverse()
    o += f'export(c) fn f({", ".join(par)}, x: u8) -> u8 {{\n {body} }}\n' + ('fn main() -> unit { unit }\n' if main else '')
    A, B = ctype.format('A'), ctype.format('B')
    H = '#ifndef LIB_H\n#define LIB_H\n#include <stdint.h>\n' + head.format('A') + (head.format('B') if two else '')
    H += f'uint8_t c1({"const " if mode == "read" else ""}{A} *l, uint8_t x);\n' + (f'uint8_t c2({B} *l);\n' if two else '') + '#endif\n'
    side = '#include "lib.h"\n#include <stdio.h>\n' + f'uint8_t c1({"const " if mode == "read" else ""}{A} *l, uint8_t x) {{ printf("c1 %d ", l->n); return (uint8_t)(x + l->n); }}\n' + (f'uint8_t c2({B} *l) {{ printf("c2 %d ", l->n); return 0; }}\n' if two else '')
    args = ['&a'] + (['&b'] if len(par) == 2 else [])
    if other == 'comes first': args.reverse()
    drive = '#include "lib.h"\n#include "p.h"\n#include <stdio.h>\nint main(void) {\n' + f' {A} a = {{5}}; (void)a;\n' + (f' {B} b = {{9}}; (void)b;\n' if two else '') + f' printf("%d\\n", f({", ".join(args)}, 7)); return 0; }}\n'
    k = CALLS.get(use, 0)
    return o, H, side, drive, ('c2 9 ' if other == 'given to C' else '') + 'c1 5 ' * k + f'{7 + 5 * k}\n'


def one(a):
    x, wrong, cc = a
    o, H, side, drive, want = unit(*x, wrong=wrong)
    with tempfile.TemporaryDirectory() as d:
        for n, t in (('u.nl', o), ('lib.h', H), ('side.c', side), ('drive.c', drive)): open(d + '/' + n, 'w').write(t)
        q = subprocess.run([N, '--check', 'u.nl'], capture_output=True, text=True, cwd=d)
        if q.returncode: return 'refused ' + (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', q.stderr[:60]])[1]
        if wrong: return 'ACCEPTED'
        q = subprocess.run([N, '--emit-c-library', 'p', 'u.nl', '--c-header', 'lib.h'], capture_output=True, text=True, cwd=d)
        if q.returncode: return 'no C ' + (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', q.stderr[:60]])[1]
        for opt in ('-O0', '-O2'):
            q = subprocess.run([cc, '-std=c17', '-Wall', '-Wextra', opt, '-I.', *sorted(os.path.basename(f) for f in glob.glob(d + '/*.c')), '-o', 'x'], capture_output=True, text=True, cwd=d)
            if q.returncode: return 'C does not compile: ' + re.sub(r'\d+', 'N', (re.search(r'error: (.*)', q.stderr) or ['', q.stderr[:80]])[1])[:60]
            p = subprocess.run(['./x'], capture_output=True, text=True, cwd=d)
            if p.stdout != want: return f'WRONG VALUE {p.stdout!r} not {want!r}'
    return 'ok'


if __name__ == '__main__':
    N = os.path.abspath(sys.argv[1])
    CC = sys.argv[sys.argv.index('--cc') + 1].split(',') if '--cc' in sys.argv else ['gcc-14', 'clang']
    X = list(itertools.product(USE, ('read', 'write'), SPELL, OTHER, (False, True)))
    J = [(x, False, c) for x in X for c in CC]
    J += [(x, 'other type', CC[0]) for x in X if x[3] in ('received', 'given to C', 'comes first') and re.search(r'\b(c1|g)\(a,', USE[x[0]][1])]
    J += [(x, 'read', CC[0]) for x in X if x[1] == 'write' and re.search(r'\b(c1|g)\(a,', USE[x[0]][1])]
    with ThreadPoolExecutor(4) as e: R = list(e.map(one, J))
    T = collections.defaultdict(collections.Counter)
    for (x, w, c), r in zip(J, R):
        T[('wrong: ' + w) if w else 'right, ' + c, x[0]][r] += 1
        if '--list' in sys.argv and r != 'ok' and not (w and r.startswith('refused')): print(x, w, c, r, sep='\t')
    print('| | the ref is | units | result |\n| --- | --- | ---: | --- |')
    for (g, u), t in sorted(T.items()): print(f'| {g} | {u} | {sum(t.values())} | ' + '; '.join(f'{r}: {n}' for r, n in t.most_common()) + ' |')

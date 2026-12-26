#!/usr/bin/env python3
"""operator_after.py NEWLANGC …: which operand does an operator after a construct that ends in } take (#2548, #2543 G6)?

By the specification `if (c) { a } else { b } + d` is (if …) + d. Read as `… else { b + d }` the program is as well typed and gives another value without a word.
The whole product of construct, operator, place of the expression and arm taken; the numbers are chosen so that the two readings differ. The program exits normally only with the value of the specification.
Counts per compiler: right value, the other reading (accepted and the assert fails), CHECK refuses, no C."""
import collections
import itertools
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
CONSTRUCT = {  # text, value when k is 1, value when k is 0
    'if': ('if (k == T(1)) { T(12) } else { T(9) }', 12, 9),
    'if in else': ('if (k == T(1)) { T(12) } else { if (k == T(7)) { T(5) } else { T(9) } }', 12, 9),
    'if with locals': ('if (k == T(1)) { let p = T(12); p } else { let q = T(9); q }', 12, 9),
    'match': ('match o { Some(v) => { if (v < T(20)) { v } else { T(5) } }, None => { T(9) }, }', 12, 9),
    'loop': ('loop (i = T(0)) { if (i < T(9)) { continue(i + T(1)); } else { break i; } }', 9, 9),
    'loan': ('loan_read(l) { |r| if (read(r) < T(9)) { read(r) } else { T(5) } }', 1, 0),
    'block': ('{ let p = T(9); p }', 9, 9)}
OP = {'+': lambda a, b: a + b, '-': lambda a, b: a - b, '*': lambda a, b: a * b, '/': lambda a, b: a // b, '%': lambda a, b: a % b}
CMP = {'<': lambda a, b: a < b, '<=': lambda a, b: a <= b, '>': lambda a, b: a > b, '>=': lambda a, b: a >= b, '==': lambda a, b: a == b, '!=': lambda a, b: a != b}
PLACE = {  # f(k) -> R, X the expression
    'let': 'let x = X; x', 'tail': 'X', 'return': 'return X;', 'argument': 'id(X)', 'right of let in arm': 'if (k < T(9)) { let x = X; x } else { Z }'}
HEAD = 'fn id(x: R) -> R { x }\nfn f(k: T, o: Option<T>) -> R { let l = k; BODY }\nfn main() -> unit { let q = u32(3); let r = f(T(K), O); NOTassert(TEST); unit }\n'


def programs():
    for t, c, (o, g), p, k, left in itertools.product(('u8', 'usize'), CONSTRUCT, (OP | CMP).items(), PLACE, (1, 0), (True, False)):
        text, one, zero = CONSTRUCT[c]
        a, b = (one if k else zero), 2
        if not left and (o in '/%' or o == '-'):
            continue  # needs a proof about the construct
        if left and o == '-' and (c == 'loan' or c == 'loop'):
            continue
        v = g(a, b) if left else g(b, a)
        x = f'{text} {o} T(2)' if left else f'T(2) {o} {text}'
        r = 'bool' if o in CMP else 'T'
        test = ('r' if v else 'n') if r == 'bool' else f'r == T({v})'
        s = HEAD.replace('BODY', PLACE[p]).replace('X', x).replace('Z', 'false' if r == 'bool' else 'T(0)').replace('R', r).replace('TEST', test).replace('NOT', 'let n = if (r) { false } else { true }; ' if test == 'n' else '')
        s = s.replace('K', str(k)).replace('O)', 'Option<T>::Some(T(12)))' if k else 'Option<T>::None)').replace('T(', t + '(').replace(': T', ': ' + t).replace('<T>', f'<{t}>').replace('-> T', '-> ' + t)
        yield (t, c, o, p, 'left' if left else 'right'), s


def one(a):
    k, s = a
    with tempfile.TemporaryDirectory() as d:
        n = d + '/a.nl'
        open(n, 'w').write(s)
        q = subprocess.run([C, n], capture_output=True, text=True)
        if q.returncode:
            m = q.stderr.split('[')[-1].split(']')[0]
            return k, ('no C ' if q.returncode == 4 else 'refused ') + m, s
        open(d + '/a.c', 'w').write(q.stdout)
        subprocess.run(['gcc-14', '-std=c17', '-O1', d + '/a.c', '-o', d + '/a'], check=True)
        return k, 'right value' if not subprocess.run([d + '/a'], capture_output=True).returncode else 'ANOTHER VALUE', s


if __name__ == '__main__':
    P = list(programs())
    for C in sys.argv[1:]:
        with ThreadPoolExecutor(int(os.environ.get('JOBS', 4))) as e:
            R = list(e.map(one, P))
        print(f'\n{os.path.basename(C)}: {len(P)} programs')
        for at, h in ((None, 'all'), (1, 'construct'), (3, 'place'), (4, 'side of the construct')):
            T = collections.defaultdict(collections.Counter)
            for k, r, _ in R:
                T[k[at] if at else 'all'][r] += 1
            H = sorted({x for v in T.values() for x in v}, key=lambda x: (x != 'right value', x != 'ANOTHER VALUE', x))
            print(f'\n| {h} | ' + ' | '.join(H) + ' |\n| --- |' + ' ---: |' * len(H))
            for x in T:
                print(f'| {x} | ' + ' | '.join(str(T[x][y]) for y in H) + ' |')
        seen = set()
        for k, r, s in R:
            if r != 'right value' and (r, k[1]) not in seen and os.environ.get('SHOW'):
                seen.add((r, k[1]))
                print(r, k, s)

#!/usr/bin/env python3
"""noise.py NEWLANGC …: does a comparison that has nothing to do with the matter change the answer (#2554)?

Every program has a chain of comparisons, one operation in the innermost arm, and K comparisons between other values.
  right        the chain proves the operation
  wrong        one link of the chain is too weak: must be refused, for every K
  never        i < a < … < 1, so the arm is never entered (the example of Track F); for the addition the first link alone proves it
  cycle        a < b < … < a among other values, so the arm is never entered, and nothing is known about i: refused without the noise, so it must stay refused
Prints for each compiler how the answers change with K, and every program where K turned a refusal into an acceptance."""
import collections
import itertools
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
LINKS, KS = (2, 3, 4, 5, 6, 7, 8, 9), (0, 8, 24, 30, 42, 56, 72, 90)
DENSE = [(a, b) for m in range(1, 11) for a, b in [(m, j) for j in range(m)] + [(j, m) for j in range(m)]]  # every pair of the first values, both ways
OP = {'element': 'usize(read(element(s, i)))', 'add': 'i + usize(1)', 'subtract': 'n - i'}
NOISE = {'chain': lambda j: (f'z{j} < z{j + 1}', j + 2), 'pairs': lambda j: (f'z{2 * j} <= z{2 * j + 1}', 2 * j + 2), 'unequal': lambda j: (f'z{j} != z{j + 1}', j + 2), 'numbers': lambda j: (f'z{j} < usize({1000 + 7 * j})', j + 1),
         'dense': lambda j: (f'z{DENSE[j][0]} <= z{DENSE[j][1]}', max(DENSE[j]) + 1), 'dense, near': lambda j: (f'z{DENSE[j][0]} <= z{DENSE[j][1]}' if j else 'i <= z0', max(DENSE[j]) + 1),
         'star': lambda j: (f'z0 <= z{j + 1}', j + 2), 'near': lambda j: (f'i <= z{j}', j + 1)}


def program(kind, links, op, noise, k, first):
    top = {'element': 'len(s)', 'add': 'n', 'subtract': 'n'}[op]
    weak = kind == 'wrong'
    names = ['i'] + [f'a{j}' for j in range(links - 1)]
    C = [f'{a} <= {b}' for a, b in zip(names, names[1:])]
    if kind == 'never': C = [f'i < {names[1]}'] + C[1:] + [f'{names[-1]} < usize(1)']
    elif kind == 'cycle': C = C[1:] + ([f'{names[-1]} < {names[1]}'])
    else:
        last = {'element': f'{names[-1]} < {top}', 'add': f'{names[-1]} < {top}', 'subtract': f'{names[-1]} <= {top}'}[op]
        C += [last]
        if weak: C[-1] = {'element': f'{names[-1]} <= {top}', 'add': f'{names[-1]} <= {top}', 'subtract': f'{top} <= {names[-1]}'}[op]
    N, most = [], 0
    for j in range(k):
        t, m = NOISE[noise](j); N.append(t); most = max(most, m)
    A = N + C if first else C + N
    P = ['s: span<read,u8>', 'i: usize', 'n: usize'] + [f'{a}: usize' for a in names[1:]] + [f'z{j}: usize' for j in range(most)]
    A = [' && '.join(A[j:j + 4]) for j in range(0, len(A), 4)]  # four to an if, for the depth of the syntax
    return f'fn f({", ".join(P)}) -> usize {{\n' + ''.join(f' if ({c}) {{\n' for c in A) + f' {OP[op]}\n' + ' } else { usize(0) }' * len(A) + '\n}\nfn main() -> unit { unit }\n'


def ask(a):
    nl, t = a
    with tempfile.NamedTemporaryFile('w', suffix='.nl') as f:
        f.write(t); f.flush()
        q = subprocess.run([nl, '--check', f.name], capture_output=True, text=True)
    return 'accepted' if not q.returncode else (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', f'CRASH {q.returncode}'])[1]


def main():
    X = [x for x in itertools.product(('right', 'wrong', 'never', 'cycle'), LINKS, OP, NOISE, (True, False))]
    T = {(x, k): program(*x[:4], k, x[4]) for x in X for k in KS}
    with ThreadPoolExecutor(3) as ex:
        for nl in sys.argv[1:]:
            R = dict(zip(T, ex.map(ask, ((os.path.abspath(nl), t) for t in T.values()))))
            print(f'\n## {os.path.basename(nl)}: {len(T)} programs\n\n| kind | links | ' + ' | '.join(f'K={k}' for k in KS) + ' |\n| --- | ---: |' + ' --- |' * len(KS))
            for kind in ('right', 'wrong', 'never', 'cycle'):
                for n in LINKS:
                    row = []
                    for k in KS:
                        c = collections.Counter(R[x, k] for x in X if x[0] == kind and x[1] == n)
                        row.append('; '.join(f'{ {"accepted": "yes", "PROOF-SEARCH-LIMIT": "limit"}.get(a, "no" if "CRASH" not in a and "RESOURCE" not in a and "DEPTH" not in a else a)} {b}' for a, b in c.most_common()))
                    if any(row): print(f'| {kind} | {n} | ' + ' | '.join(row) + ' |')
            flips = [(x, k) for x in X for k in KS if x[0] != 'right' and R[x, k] == 'accepted' and R[x, 0] != 'accepted']
            print(f'\nrefused without the noise, accepted with it: {len(flips)}'); print(*flips[:12], sep='\n')
            print('right, and refused:', sum(R[x, k] != 'accepted' for x in X for k in KS if x[0] == 'right'), collections.Counter(R[x, k] for x in X for k in KS if x[0] == 'right'))


main()

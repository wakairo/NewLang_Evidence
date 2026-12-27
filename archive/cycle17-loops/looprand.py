#!/usr/bin/env python3
"""looprand.py COUNT SEED BASE CANDIDATE: owners around loops (#2557, sections 27.5 to 27.9, Track T).

A function makes one or two owners and has loops that carry them, use them, hand them out with break, or end them and return; loops may hold loops.
The model runs n = 0 to 4 with both values of c. A program is wrong when an owner is ended two times, used after its end, or never ended.
Half of the programs are right by construction; the others have one place changed, and the model judges them again."""
import collections
import copy
import os
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
HEAD = '''struct Own { d: LifetimeDomain, k: u8 }
fn end_own(o: Own) -> unit { let Own { d, k } = o; finalize_domain(d) }
fn same(o: LifetimeDomain) -> LifetimeDomain { o }
'''


class Wrong(Exception):
    pass


class Gen:
    def __init__(s, R):
        s.R, s.n = R, 0

    def name(s, p):
        s.n += 1
        return f'{p}{s.n}'

    def cond(s, I):
        return s.R.choice(['c', 'n > 2', 'n == 1'] + [f'{i} == {s.R.randrange(3)}' for i in I] + [f'{i} < {s.R.randrange(1, 4)}' for i in I])

    def uses(s, A):
        return []  # a loan of a domain that never held a root is refused (ALLOCATED-DOMAIN-LOAN), so nothing is only used

    def seq(s, A, I, depth):
        """Statements, and the owners that are there after them."""
        R, out, A = s.R, [], dict(A)
        out += s.uses(A)
        if R.random() < .2:
            o = s.name('o'); t = R.choice('DDS'); out.append(['new', o, t]); A[o] = t
        if A and R.random() < .2:
            o = R.choice(list(A)); q = s.name('o'); out.append(['move', q, o, A[o]]); A[q] = A.pop(o)
        if A and R.random() < .15:
            o = R.choice(list(A)); out.append(['if', s.cond(I), [['end', o, A[o]]], [['end', o, A[o]]]]); A.pop(o)
        if depth and R.random() < .75:
            x, A = s.loop(A, I, depth); out.append(x)
            if R.random() < .25 and depth > 1:
                x, A = s.loop(A, I, depth - 1); out.append(x)
        out += s.uses(A)
        return out, A

    def finish(s, A, I):
        o = [['end', a, t] for a, t in A.items()]; s.R.shuffle(o)
        return o + [['ret', s.R.choice(['n', *I])]]

    def loop(s, A, I, depth):
        R, A = s.R, dict(A)
        i, C, inner = s.name('i'), [], {}
        for o in list(A):
            if R.random() < .5 and len(C) < 2:
                p = s.name('p'); C.append([p, o, A[o]]); inner[p] = A.pop(o)
        if not C and R.random() < .15:
            p = s.name('p'); C.append([p, None, 'D']); inner[p] = 'D'
        give = R.choice([None, *inner]) if inner else None
        only = R.random() < .15  # no break: every way out is a return
        rest = dict(A)  # what the loop does not carry must be there again on each edge

        def edge(B, last):
            if last and (only or R.random() < .15):
                return s.finish(B, I + [i])
            if last:
                e = [['end', a, t] for a, t in B.items() if a not in rest and a != give]
                return e + [['break', give, i]]
            return [['continue', i, [c[0] for c in C]]]
        body, B = s.seq({**rest, **inner}, I + [i], depth - 1 if R.random() < .5 else 0)
        # what the body took or made has to be put right: only bodies that keep every name are used
        if set(B) != {*rest, *inner}:
            body, B = s.uses({**rest, **inner}), {**rest, **inner}
        lim = R.choice(['n', '2', '3'])
        stop = edge(B, True)
        go = edge(B, False)
        if R.random() < .35:
            go = [['if', s.cond(I + [i]), edge(B, True) if not (only and False) else go, go]]
        x = ['loop', i, C, body + [['if', f'{i} < {lim}', go, stop]], s.name('r'), give]
        if give:
            rest[x[4]] = inner[give]
        return x, rest


def make(R):
    g = Gen(R); A, st = {}, []
    for _ in range(R.choice([1, 1, 2])):
        o, t = g.name('o'), R.choice('DDS'); st.append(['new', o, t]); A[o] = t
    a, A = g.seq(A, [], 2)
    return st + a + g.finish(A, [])


def lit(c):
    return re.sub(r'\b(\d+)\b', r'u8(\1)', c)


def body(st):
    L = []
    for x in st:
        k = x[0]
        if k == 'new': L.append(f'let {x[1]} = ' + ('lifetime_domain();' if x[2] == 'D' else 'Own { d: lifetime_domain(), k: u8(1) };'))
        elif k == 'move': L.append(f'let {x[1]} = ' + (f'same({x[2]});' if x[3] == 'D' else f'{x[2]};'))
        elif k == 'use': L.append(f'loan_read({x[1]}) {{ |s| unit }};')
        elif k == 'end': L.append(('finalize_domain' if x[2] == 'D' else 'end_own') + f'({x[1]});')
        elif k == 'if': L.append(f'if ({lit(x[1])}) {{\n{body(x[2])} }} else {{\n{body(x[3])} }}' + ('' if x[2] and x[2][-1][0] in ('ret', 'break', 'continue', 'if') else ';'))
        elif k == 'loop': L.append(f'let {x[4]} = loop ({", ".join([f"{x[1]} = u8(0)"] + [f"{p} = " + (o or "lifetime_domain()") for p, o, t in x[2]])}) {{\n{body(x[3])} }};')
        elif k == 'continue': L.append(f'continue({", ".join([x[1] + " + u8(1)", *x[2]])});')
        elif k == 'break': L.append(f'break {x[1] or x[2]};')
        else: L.append(f'return {x[1]};')
    if not st or st[-1][0] in ('use', 'end', 'move', 'new', 'loop'): L.append('unit')
    return '\n'.join(L)


def text(p):
    return HEAD + 'fn f(n: u8, c: bool) -> u8 {\n' + body(p) + '\n}\n'


class Jump(Exception):
    pass


def run(p, n, c):
    live, count = set(), [0]

    def new():
        count[0] += 1; live.add(count[0]); return count[0]

    def get(E, o):
        if o not in E or E[o] not in live: raise Wrong
        return E[o]

    def go(st, E):
        for x in st:
            k = x[0]
            if k == 'new': E[x[1]] = new()
            elif k == 'move': E[x[1]] = get(E, x[2]); del E[x[2]]
            elif k == 'use': get(E, x[1])
            elif k == 'end': live.discard(get(E, x[1])); del E[x[1]]
            elif k == 'if':
                r = go(x[2] if eval(x[1], {}, E) else x[3], E)
                if r: return r
            elif k == 'loop':
                at, V = 0, [new() if o is None else get(E, o) for _, o, _ in x[2]]
                for _, o, _ in x[2]:
                    if o: E.pop(o, None)
                while True:
                    if at > 9: raise Wrong
                    for (q, _, _), v in zip(x[2], V): E[q] = v
                    E[x[1]] = at
                    r = go(x[3], E)
                    if r is None or r[0] == 'ret': 
                        if r is None: raise Wrong
                        return r
                    if r[0] == 'continue': at, V = at + 1, r[1]; continue
                    for q in [x[1]] + [q for q, _, _ in x[2]]: E.pop(q, None)
                    E[x[4]] = r[1]; break
            elif k == 'continue':
                V = [get(E, o) for o in x[2]]
                if len(set(V)) < len(V): raise Wrong
                for o in x[2]: E.pop(o, None)
                return 'continue', V
            elif k == 'break': return 'break', get(E, x[1]) if x[1] else E[x[2]]
            else: return 'ret', E[x[1]]
    r = go(p, dict(n=n, c=c))
    if live or not r: raise Wrong
    return r[1]


def judge(p):
    try:
        return [run(p, n, c) for n in range(5) for c in (False, True)]
    except (Wrong, KeyError):
        return None


def mutate(p, R):
    q, S = copy.deepcopy(p), []

    def walk(st):
        for i, x in enumerate(st):
            if x[0] in ('end', 'use', 'continue', 'break', 'if', 'new', 'move'): S.append((st, i))
            if x[0] == 'if': walk(x[2]); walk(x[3])
            if x[0] == 'loop': walk(x[3])
    walk(q)
    E = [(s, i) for s, i in S if s[i][0] == 'end']
    st, i = R.choice(E if E and R.random() < .6 else S); x = st[i]
    if x[0] == 'end':
        if R.random() < .5: del st[i]
        elif R.random() < .5: st.insert(i, list(x))
        elif E: st[i] = list(R.choice(E)[0][0]) if R.random() < .1 else ['if', R.choice(['c', 'n == 1']), [x], [['use', x[1]]]]
    elif x[0] == 'use': st[i] = ['end', x[1], 'D']
    elif x[0] == 'continue' and x[2]: st.insert(i, ['end', R.choice(x[2]), 'D'])
    elif x[0] == 'break': st.insert(i, ['end', x[1], 'D']) if x[1] else None
    elif x[0] == 'if': x[2], x[3] = x[3], x[2]
    elif x[0] == 'new': st.insert(i, ['new', 'z9', 'D'])
    return q


def check(b, s):
    q = subprocess.run([b, '--check', '/dev/stdin'], input=s, capture_output=True, text=True)
    m = re.search(r'\[([A-Z0-9-]+)\]', q.stderr)
    return 'accepted' if not q.returncode else m[1] if m else f'CRASH {q.returncode}'


def native(b, s, want):
    calls = '\n'.join(f'let r{i} = f(u8({i // 2}), {"true" if i % 2 else "false"}); assert(r{i} == u8({w}));' for i, w in enumerate(want))
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.nl', 'w').write(s + 'fn main() -> unit {\n' + calls + '\nunit }\n')
        q = subprocess.run([b, d + '/a.nl'], capture_output=True, text=True)
        if q.returncode: return f'exit {q.returncode} ' + (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or [0, '?'])[1]
        open(d + '/a.c', 'w').write(q.stdout)
        q = subprocess.run(['gcc', '-std=c17', '-O2', '-Wall', '-Wextra', '-Werror', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', d + '/a.c', '-o', d + '/a'], capture_output=True, text=True)
        return 'cc ' + q.stderr[:200] if q.returncode else f"runs {subprocess.run([d + '/a'], capture_output=True).returncode}"


if __name__ == '__main__':
    n, seed, B = int(sys.argv[1]), sys.argv[2], sys.argv[3:]

    def one(i):
        R = random.Random(f'{seed}/{i}'); p = make(R); kind = 'made'
        if i % 2: p, kind = mutate(p, R), 'changed'
        w, s = judge(p), text(p)
        r = [check(b, s) for b in B]
        return w is not None, r, s, kind, native(B[-1], s, w) if w is not None and r[-1] == 'accepted' and i % 4 == 0 else None
    with ThreadPoolExecutor(int(os.environ.get('JOBS', 3))) as e:
        D = list(e.map(one, range(n)))
    print(collections.Counter((x[3], 'right' if x[0] else 'wrong', *('accepted' if r == 'accepted' else 'refused' for r in x[1])) for x in D))
    for j, b in enumerate(B):
        F = [x[2] for x in D if not x[0] and x[1][j] == 'accepted']
        print(os.path.basename(b), 'FALSE ACCEPTANCES', len(F), '| right and refused', collections.Counter(x[1][j] for x in D if x[0] and x[1][j] != 'accepted').most_common(8))
        if F: open(f'/tmp/loop-false-{os.path.basename(b)}.nl', 'w').write(min(F, key=len))
    print('lost', sum(x[1][0] == 'accepted' != x[1][-1] for x in D), 'native', collections.Counter(x[4] for x in D if x[4]))
    P = [x[2] for x in D if x[0] and x[1][-1] in ('P2-SYNTAX-UNSUPPORTED', 'P5-EXPECTED-EXPRESSION') or 'INTERNAL' in x[1][-1] or 'CRASH' in x[1][-1]]
    if P: print(min(P, key=len))

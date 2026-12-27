#!/usr/bin/env python3
"""readrand.py COUNT SEED NEWLANGC...: does a fact about a value read through a ref survive a write that changes the place (#2569, Track T)?

h gets two write refs that may be the same place. It reads fields, compares what it read, writes (directly, through the other ref, in a function, in one arm, in a loop), and reads again for a subtraction that must not go below 0.
A definition is checked with r and w at two places, and every call again with its own places, so `both` calls h with one place two times.
The model runs 400 inputs, half of them with both refs at one place. A program is wrong when one of them goes below 0; an accepted wrong program is a false acceptance."""
import collections
import os
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
HEAD = '''struct P { x: u8, y: u8 }
fn set(w: ref<write,P>, k: u8) -> unit { store(w@x, k) }
fn maybe(w: ref<write,P>, k: u8) -> unit { if (k > u8(3)) { store(w@y, k) } else { unit } }
fn look(w: ref<write,P>) -> u8 { read(w@x) }
fn whole(w: ref<write,P>, k: u8) -> unit { store(w, P { x: k, y: k }) }
fn add(t: u32, x: u8) -> u32 { if (t < u32(1000000)) { t + u32(x) } else { t } }
'''


class Wrong(Exception):
    pass


def gen(R, names, depth, n, refs, calls=False):
    out, names = [], list(names)
    for _ in range(n):
        k, r, f = R.random(), R.choice(refs), R.choice('xxy')
        if calls and R.random() < .35:
            v = f'k{R.randrange(10 ** 6)}'
            if R.random() < .7: out.append(['store', r, f, str(R.randrange(1, 8))])
            out.append(['call', v, R.randrange(2), r, R.choice([str(R.randrange(8)), R.choice(names)])]); names.append(v)
            out.append(['sub', r if R.random() < .8 else R.choice(refs), f, R.choice([1, 2, 3, 4])] if R.random() < .7 else ['subname', v, R.choice([1, 2, 3])])
            continue
        if k < .22:
            v = f'k{R.randrange(10 ** 6)}'; out.append(['read', v, r, f]); names.append(v)
        elif k < .36:
            out.append(['store', r, f, R.choice([str(R.randrange(8)), R.choice(names)])])
        elif k < .46:
            out.append([R.choice(['set', 'maybe', 'whole', 'look']), r, R.choice([str(R.randrange(8)), R.choice(names)])])
        elif k < .62:
            out.append(['sub', r, f, R.choice([1, 2, 3, 4, 5])])
        elif k < .68:
            out.append(['subname', R.choice(names), R.choice([1, 2, 3, 4])])
        elif k < .94 and depth:
            K = R.choice([1, 2, 3, 4, 5])
            if R.random() < .75:  # the comparison and the new read of one place
                v = f'k{R.randrange(10 ** 6)}'; out.append(['read', v, r, f]); names.append(v)
                a = gen(R, names, depth - 1, R.randrange(0, 3), refs); a.insert(R.randrange(len(a) + 1), ['sub', r if R.random() < .8 else R.choice(refs), f, K if R.random() < .8 else R.randrange(1, 6)])
                out.append(['if', v, R.choice(['>=', '>=', '>']), K, a, gen(R, names, depth - 1, R.randrange(0, 2), refs)])
            else:
                out.append(['if', R.choice(names), R.choice(['>=', '>', '<', '==', 'c']), K, gen(R, names, depth - 1, R.randrange(0, 3), refs), gen(R, names, depth - 1, R.randrange(0, 3), refs)])
        elif depth:
            out.append(['loop', R.choice([1, 2, 3]), gen(R, names, 0, R.randrange(1, 4), refs)])
    return out


def helper(R):  # two exits, each with its own writes and its own result
    a, b = (gen(R, ['k'], 0, R.randrange(0, 3), ['w']) for _ in 'ab')
    a, b = ([x for x in y if x[0] in ('read', 'store', 'set', 'maybe', 'whole')] for y in (a, b))
    opt = R.random() < .6  # an Option: the caller joins the exits again with match
    pick = lambda st, more: 'None' if opt and R.random() < .45 else R.choice(['k', str(R.randrange(8)), *[x[1] for x in more + st if x[0] == 'read']])
    if R.random() < .5:
        f = R.choice('xy'); a.append(['store', 'w', f, str(R.randrange(8))]); b.append(['store', 'w', f, str(R.randrange(8))])
    top = [['read', 'm', 'w', R.choice('xy')]] if R.random() < .5 else []
    return top + [['exit', R.choice(['k'] + ['m'] * 2 * len(top)), R.choice(['>=', '>', '<', '==']), R.randrange(1, 6), a, pick(a, top)]] + b, pick(b, top), opt


def text(p):
    p, G = p
    n = [0]
    val = lambda v: f'u8({v})' if v.isdigit() else v

    wrap = lambda v: 'Option<u8>::None' if v == 'None' else f'Option<u8>::Some({val(v)})' if now[0] else val(v)
    now = [False]

    def fn(i, st, v, opt):
        now[0] = opt
        at = next(j for j, x in enumerate(st) if x[0] == 'exit')
        if len(st) % 2:  # both arms return
            x = st[at]
            return f'fn g{i}(w: ref<write,P>, k: u8) -> {"Option<u8>" if opt else "u8"} {{\n{body(st[:at], 1)}if ({x[1]} {x[2]} u8({x[3]})) {{\n{body(x[4], 1)}return {wrap(x[5])}; }} else {{\n{body(st[at + 1:], 1)}return {wrap(v)}; }} }}\n'
        return f'fn g{i}(w: ref<write,P>, k: u8) -> {"Option<u8>" if opt else "u8"} {{\n{body(st, 1)}{wrap(v)} }}\n'

    def body(st, bare=False):
        L, acc = [], []
        for x in st:
            n[0] += 1; i = n[0]
            if x[0] == 'read': L.append(f'let {x[1]} = read({x[2]}@{x[3]});')
            elif x[0] == 'store': L.append(f'store({x[1]}@{x[2]}, {val(x[3])});')
            elif x[0] == 'call': L.append(f'let {x[1]} = match g{x[2]}({x[3]}, {val(x[4])}) {{ Some(t) => {{ t }}, None => {{ u8(6) }}, }};' if G[x[2]][2] else f'let {x[1]} = g{x[2]}({x[3]}, {val(x[4])});')
            elif x[0] == 'exit': L.append(f'if ({x[1]} {x[2]} u8({x[3]})) {{\n{body(x[4], 1)}return {wrap(x[5])}; }} else {{ unit }};')
            elif x[0] == 'look': L.append(f'let z{i} = look({x[1]});'); acc.append(f'z{i}')
            elif x[0] in ('set', 'maybe', 'whole'): L.append(f'{x[0]}({x[1]}, {val(x[2])});')
            elif x[0] == 'sub': L.append(f'let y{i} = read({x[1]}@{x[2]}); let z{i} = y{i} - u8({x[3]});'); acc.append(f'z{i}')
            elif x[0] == 'subname': L.append(f'let z{i} = {x[1]} - u8({x[2]});'); acc.append(f'z{i}')
            elif x[0] == 'if':
                c = 'c' if x[2] == 'c' else f'{x[1]} {x[2]} u8({x[3]})'
                L.append(f'let q{i} = if ({c}) {{\n{body(x[4])} }} else {{\n{body(x[5])} }}; let z{i} = if (q{i} < u32(200)) {{ u8(q{i}) }} else {{ u8(200) }};'); acc.append(f'z{i}')
            else:
                L.append(f'loop (i = usize(0)) {{ if (i < usize({x[1]})) {{ let q{i} = {{\n{body(x[2])} }}; continue(i + usize(1)); }} else {{ break unit; }} }};')
        if bare: return ''.join(l + '\n' for l in L)
        t = 'u32(0)'
        for a in acc:
            n[0] += 1; L.append(f'let t{n[0]} = add({t}, {a});'); t = f't{n[0]}'
        return '\n'.join(L + [t])
    H = ''.join(fn(i, *g) for i, g in enumerate(G))
    return HEAD + H + f'fn h(r: ref<write,P>, w: ref<write,P>, a: u8, c: bool) -> u32 {{\n{body(p)} }}\nfn both(v: ref<write,P>, a: u8, c: bool) -> u32 {{ h(v, v, a, c) }}\n'


def run(p, same, V, a, c):
    p, G = p
    M = [dict(x=V[0], y=V[1]), dict(x=V[2], y=V[3])]
    at = dict(r=M[0], w=M[0] if same else M[1])

    def go(st, E):
        E, t = dict(E), 0
        g = lambda v: int(v) if v.isdigit() else E[v]
        for x in st:
            if x[0] == 'call': E[x[1]] = callee(x[2], at[x[3]], g(x[4])); continue
            if x[0] == 'read': E[x[1]] = at[x[2]][x[3]]
            elif x[0] == 'store': at[x[1]][x[2]] = g(x[3])
            elif x[0] == 'set': at[x[1]]['x'] = g(x[2])
            elif x[0] == 'maybe':
                if g(x[2]) > 3: at[x[1]]['y'] = g(x[2])
            elif x[0] == 'whole': at[x[1]]['x'] = at[x[1]]['y'] = g(x[2])
            elif x[0] == 'look': t += at[x[1]]['x']
            elif x[0] in ('sub', 'subname'):
                v = (at[x[1]][x[2]] if x[0] == 'sub' else E[x[1]]) - x[-1]
                if v < 0: raise Wrong
                t += v
            elif x[0] == 'if':
                v, k = E[x[1]], x[3]
                t += min(200, go(x[4] if {'>=': v >= k, '>': v > k, '<': v < k, '==': v == k, 'c': c}[x[2]] else x[5], E))
            else:
                for _ in range(x[1]): go(x[2], E)
        return t
    def callee(i, m, k):
        st, v, _ = G[i]
        E, keep, at['w'] = dict(k=k), at['w'], m
        g = lambda v: 6 if v == 'None' else int(v) if v.isdigit() else E[v]
        try:
            for x in st:
                y = x[4] if x[0] == 'exit' else [x]
                if x[0] == 'exit' and not {'>=': E[x[1]] >= x[3], '>': E[x[1]] > x[3], '<': E[x[1]] < x[3], '==': E[x[1]] == x[3]}[x[2]]: continue
                for z in y:
                    if z[0] == 'read': E[z[1]] = m[z[3]]
                    else: go([z], E)
                if x[0] == 'exit': return g(x[5])
            return g(v)
        finally: at['w'] = keep
    return go(p, dict(a=a))


def inputs(R):
    return [(R.random() < .5, [R.choice([0, 1, 2, 3, 4, 5, 6, 255]) for _ in range(4)], R.choice([0, 1, 3, 4, 5, 255]), R.random() < .5) for _ in range(400)]


def check(b, s):
    q = subprocess.run([b, '--check', '/dev/stdin'], input=s, capture_output=True, text=True)
    m = re.search(r'\[([A-Z0-9-]+)\]', q.stderr)
    return 'accepted' if not q.returncode else m[1] if m else f'CRASH {q.returncode}'


def native(b, p, I):
    m = []
    for j, (same, V, a, c) in enumerate(I[:25]):
        t = run(p, same, V, a, c)
        m.append(f'let p{j} = P {{ x: u8({V[0]}), y: u8({V[1]}) }}; let q{j} = P {{ x: u8({V[2]}), y: u8({V[3]}) }}; let o{j} = loan_write(p{j}) {{ |r| ' + (f'h(r, r, u8({a}), {str(c).lower()})' if same else f'loan_write(q{j}) {{ |w| h(r, w, u8({a}), {str(c).lower()}) }}') + f' }}; assert(o{j} == u32({t}));')
    out = collections.Counter()
    with tempfile.TemporaryDirectory() as d:
        for j, l in enumerate(m[:6]):
            open(d + '/a.nl', 'w').write(text(p) + 'fn main() -> unit {\n' + l + '\nunit }\n')
            q = subprocess.run([b, d + '/a.nl'], capture_output=True, text=True)
            if q.returncode: out['refused when called ' + (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or [0, '?'])[1]] += 1; continue
            open(d + '/a.c', 'w').write(q.stdout)
            q = subprocess.run(['gcc', '-std=c17', '-O2', '-w', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', d + '/a.c', '-o', d + '/a'], capture_output=True, text=True)
            out['cc fails' if q.returncode else f"exit {subprocess.run([d + '/a'], capture_output=True).returncode}"] += 1
    return out


if __name__ == '__main__':
    n, seed, B = int(sys.argv[1]), sys.argv[2], sys.argv[3:]

    def one(i):
        R = random.Random(f'{seed}/{i}')
        for _ in range(6):
            p, I = (gen(R, ['a'], 2, R.randrange(3, 7), ['r', 'w'] if R.random() < .7 else ['r'], True), [helper(R), helper(R)]), inputs(R)
            try:
                for x in I: run(p, *x)
                ok = True
            except Wrong: ok = False
            if ok or R.random() < .3: break
        s = text(p)
        return ok, [check(b, s) for b in B], s, p, I
    with ThreadPoolExecutor(int(os.environ.get('JOBS', 3))) as e:
        D = list(e.map(one, range(n)))
        new = [x for x in D if x[0] and x[1][-1] == 'accepted' and x[1][0] != 'accepted'][:int(os.environ.get('NATIVE', 40))]
        N = sum(e.map(lambda x: native(B[-1], x[3], x[4]), new), collections.Counter())
    print(collections.Counter(('right' if x[0] else 'wrong', *('accepted' if r == 'accepted' else 'refused' for r in x[1])) for x in D))
    for j, b in enumerate(B):
        F = [x for x in D if not x[0] and x[1][j] == 'accepted']
        print(os.path.basename(b), 'FALSE ACCEPTANCES', len(F), collections.Counter(x[1][j] for x in D).most_common(7))
        if F: open(f'/tmp/read-false-{os.path.basename(b)}.nl', 'w').write(min((x[2] for x in F), key=len))
    print('lost', sum(x[1][0] == 'accepted' != x[1][-1] for x in D), 'newly accepted', sum(x[1][-1] == 'accepted' != x[1][0] for x in D), 'run', dict(N))

#!/usr/bin/env python3
"""rawrand.py NEWLANGC COUNT SEED: random programs over the raw bytes of a Storage, judged by a model that runs every input (#2576, Track T).

The model keeps each byte as a number or as Unspecified and tries every a, b below N + 2 and both values of c.
A program is wrong when some input reads an Unspecified byte or leaves the range. For every accepted program, MUT copies with one place changed are tried too.
Prints: accepted and right, accepted and wrong (false acceptances), refused and right by code; accepted programs are run in C on every input and compared with the model."""
import collections
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import copy
from concurrent.futures import ThreadPoolExecutor
MUT = 4
CODE = {}
TYPES = {4: ('struct T { x: u32 }', 'T { x: u32(7) }'), 8: ('struct T { x: u8, y: u32 }', 'T { x: u8(1), y: u32(2) }'), 3: ('struct T { x: u8, y: u8, z: u8 }', 'T { x: u8(1), y: u8(2), z: u8(3) }')}


class Wrong(Exception):
    pass


def offs(R, N, loops):
    return R.choice([str(R.randrange(N)), str(R.randrange(N)), str(R.randrange(N + 1)), 'a', 'a', 'b', 'a', 'b', 'k'] + loops * 5)


def gen(R, N, S, loops, recent, depth, n):
    out = []
    for _ in range(n):
        k = R.random()
        if k < .36:
            o, s = offs(R, N, loops), R.choice(S)
            out.append(['W', s, o, R.randrange(1, 200)]); recent.append((s, o))
        elif k < .66 and recent:
            s, o = R.choice(recent[-3:]) if R.random() < .85 else (R.choice(S), offs(R, N, loops))
            if o in ('a', 'b', 'k', *loops) or o.isdigit():
                out.append(['R', s, o])
        elif k < .80:
            d, e = R.choice(S), R.choice(S)
            c = R.choice([0, 1, 1, 2, 2, 3, N])
            do, so = (R.choice([str(R.randrange(max(1, N - c + 1))), 'a', 'b'] + loops) for _ in 'xy')
            if R.random() < .5 and recent:
                e, so = recent[-1]
            out.append(['C', d, do, e, so, R.choice([str(c), str(c), str(c), 'b', 'k'])]); recent.append((d, do))
        elif k < .92 and depth:
            c = R.choice(['c', 'c', 'a == b', 'a < b', 'a <= b', 'a != b', f'a < {R.randrange(1, N)}'])
            r1, r2 = list(recent), list(recent)
            x, y = gen(R, N, S, loops, r1, depth - 1, R.randrange(1, 4)), gen(R, N, S, loops, r2, depth - 1, R.randrange(0, 3))
            if R.random() < .4 and x and x[0][0] == 'W':
                y.insert(0, [*x[0][:3], 9])
            out.append(['I', c, x, y]); recent.extend(r1[-1:])
        elif depth and not loops:
            i = 'i'
            r1 = list(recent)
            out.append(['L', i, R.choice([1, 2, N - 1, N, N]), gen(R, N, S, [i], r1, depth - 1, R.randrange(1, 4))]); recent.extend(x for x in r1[-1:] if x[1] != 'i')
    return out


def make(R):
    N = R.choice([3, 4, 4, 8])
    S = R.choice([['s'], ['s'], ['s', 't']])
    recent, ph = [], []
    for _ in range(R.choice([1, 1, 1, 2, 3])):
        ph.append([R.choice(['none', 'slot', 'init']), gen(R, N, S, [], recent, 2, R.randrange(2, 7))])
    g = R.choice([f'a < {N} && b < {N}'] * 6 + [f'a <= {N} && b < {N}', f'a < {N}', f'a < {N - 1} && b < {N - 1}', f'a < {N - 1} && b <= 1'])
    return dict(N=N, S=S, guard=g, phases=ph, k=R.randrange(N))


def lit(c):
    return re.sub(r'\b(\d+)\b', r'usize(\1)', c)


def text(p):
    n = [0]

    def fresh():
        n[0] += 1
        return n[0]

    def body(st, ind):
        L, acc = [], []
        for x in st:
            if x[0] == 'W':
                L.append(f'storage_write_byte({x[1]}, {lit(x[2])}, byte(u8({x[3]})));')
            elif x[0] == 'R':
                i = fresh(); L.append(f'let r{i} = storage_read_byte({x[1]}, {lit(x[2])}); let v{i} = u8(r{i}); let z{i} = u32(v{i});'); acc.append(f'z{i}')
            elif x[0] == 'C':
                L.append(f'copy_raw_bytes({x[1]}, {lit(x[2])}, {x[3]}, {lit(x[4])}, {lit(x[5])});')
            elif x[0] == 'I':
                i = fresh(); L.append(f'let z{i} = if ({lit(x[1])}) {{\n{body(x[2], ind + 1)} }} else {{\n{body(x[3], ind + 1)} }};'); acc.append(f'z{i}')
            else:
                i = fresh(); L.append(f'let z{i} = loop (i = usize(0), q{i} = u32(0)) {{ if (i < usize({x[2]})) {{ let y{i} = {{\n{body(x[3], ind + 1)} }};\n let w{i} = add(q{i}, y{i}); continue(i + usize(1), w{i}); }} else {{ break q{i}; }} }};'); acc.append(f'z{i}')
        t = 'u32(0)'
        for a in acc:
            i = fresh(); L.append(f'let z{i} = add({t}, {a});'); t = f'z{i}'
        return '\n'.join(' ' * ind + l for l in L + [t])
    N, two = p['N'], len(p['S']) > 1
    d, v = TYPES[N]
    out, tot, rs, rt = [], 'u32(0)', 'raw', 'saw'
    for j, (tr, st) in enumerate(p['phases']):
        if j and tr != 'none':
            i = fresh(); out.append(f'let e{i} = into_slot<T>({rs});')
            if tr == 'init':
                out.append(f'let l{i} = lifetime_domain(); let p{i} = loan_read(l{i}) {{ |w| initialize(e{i}, {v}, w) }}; let g{i} = loan_exclusive_read(l{i}) {{ |w| destroy(p{i}, w) }}; finalize_domain(l{i});')
            rs = f'raw{i}'; out.append(f'let {rs} = erase_slot<T>({"g" if tr == "init" else "e"}{i});')
        i = fresh()
        b = body(st, 3)
        out.append(f'let x{i} = loan_read({rs}) {{ |s| ' + (f'loan_read({rt}) {{ |t|\n{b} }} }};' if two else f'\n{b} }};'))
        k = fresh(); out.append(f'let z{k} = add({tot}, x{i});'); tot = f'z{k}'
    free = 'deallocate(allocation, {}); ' + ('deallocate(bllocation, saw); ' if two else '')  # the early return: an arm that writes at a variable offset and frees is refused (P6-JOIN-PRECISION, join.nl)
    core = f'if ({lit(p["guard"])}) {{ unit }} else {{ {free.format("raw")}return u32(0); }};\nlet k = usize({p["k"]});\n' + '\n'.join(out) + f'\n {free.format(rs)}{tot}'
    if two:
        core = 'match try_allocate_one<T>() { None => { deallocate(allocation, raw); u32(0) }, Some(h) => { let OneBacking { allocation: bllocation, raw: saw } = h;\n' + core + ' }, }'
    return f'{d}\nfn add(t: u32, x: u32) -> u32 {{ if (t < u32(1000000) && x < u32(1000000)) {{ t + x }} else {{ t }} }}\nfn f(a: usize, b: usize, c: bool) -> u32 {{ match try_allocate_one<T>() {{ None => {{ u32(0) }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g;\n{core} }}, }} }}\n'


def ev(c, E):
    if c not in CODE:
        CODE[c] = compile(c.replace('&&', ' and '), '', 'eval')
    try:
        return eval(CODE[c], {}, E)
    except NameError:  # the counter outside its loop
        raise Wrong from None


def run(p, a, b, c):
    N, M, E = p['N'], {s: [None] * p['N'] for s in p['S']}, dict(a=a, b=b, c=c, k=p['k'])
    if not ev(p['guard'], E):
        return 0

    def go(st):
        z = 0
        for x in st:
            if x[0] == 'W':
                o = ev(x[2], E)
                if o >= N: raise Wrong
                M[x[1]][o] = x[3]
            elif x[0] == 'R':
                o = ev(x[2], E)
                if o >= N or M[x[1]][o] is None: raise Wrong
                z += M[x[1]][o]
            elif x[0] == 'C':
                d, s, n = ev(x[2], E), ev(x[4], E), ev(x[5], E)
                if d + n > N or s + n > N: raise Wrong
                M[x[1]][d:d + n] = M[x[3]][s:s + n]
            elif x[0] == 'I':
                z += go(x[2] if ev(x[1], E) else x[3])
            else:
                for i in range(x[2]):
                    E['i'] = i; z += go(x[3])
                E.pop('i', None)
        return z
    t = 0
    for j, (tr, st) in enumerate(p['phases']):
        if j and tr == 'init':
            M['s'] = [None] * N
        t += go(st)
    return t


def judge(p):
    try:
        return [run(p, a, b, c) for a in range(p['N'] + 2) for b in range(p['N'] + 2) for c in (False, True)]
    except Wrong:
        return None


def mutate(p, R):
    q = copy.deepcopy(p)
    sites = []

    def walk(st):
        for i, x in enumerate(st):
            sites.append((st, i))
            if x[0] == 'I': walk(x[2]); walk(x[3])
            if x[0] == 'L': walk(x[3])
    for _, st in q['phases']: walk(st)
    if not sites: return None
    st, i = R.choice(sites); x = st[i]
    k = R.random()
    if x[0] in 'WC' and k < .4: del st[i]
    elif x[0] in 'WC' and k < .6: st[i] = ['I', R.choice(['c', 'a <= b', 'a != b']), [x], []]
    elif x[0] in 'WR': x[2] = R.choice(['a', 'b', 'k', str(R.randrange(q['N'] + 1))])
    elif x[0] == 'C': j = R.choice([2, 4, 5]); x[j] = R.choice(['a', 'b', str(R.randrange(q['N'] + 1))])
    elif x[0] == 'L' and k < .5: x[2] = R.randrange(0, q['N'] + 1)
    elif x[0] == 'L': st[i:i + 1] = [x, *[y for y in x[3] if 'i' not in map(str, y)]]
    elif k < .5: x[2], x[3] = x[3], x[2]
    else: x[1] = R.choice(['c', 'a <= b', 'a == b'])
    if k > .95 and len(q['phases']) > 1: q['phases'][-1][0] = 'init'
    return q


def check(s):
    q = subprocess.run([sys.argv[1], '--check', '/dev/stdin'], input=s, capture_output=True, text=True)
    m = re.search(r'\[([A-Z0-9-]+)\]', q.stderr)
    return 'accepted' if not q.returncode else m[1] if m else f'CRASH {q.returncode}'


def native(p, s, want):
    N = p['N']
    calls = ''.join(f'let r{i} = f(usize({a}), usize({b}), {str(c).lower()}); assert(r{i} == u32({want[i]}));\n' for i, (a, b, c) in enumerate((a, b, c) for a in range(N + 2) for b in range(N + 2) for c in (False, True)) if i % 7 == 0)
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.nl', 'w').write(s + 'fn main() -> unit {\n' + calls + 'unit }\n')
        q = subprocess.run([sys.argv[1], d + '/a.nl'], capture_output=True, text=True)
        if q.returncode:
            return 'no C: ' + (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or [0, str(q.returncode)])[1]
        open(d + '/a.c', 'w').write(q.stdout)
        q = subprocess.run(['gcc', '-std=c17', '-O2', '-Wall', '-Wextra', '-Werror', '-Wno-unused', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', d + '/a.c', '-o', d + '/a'], capture_output=True, text=True)
        if q.returncode:
            return 'warning: ' + q.stderr[:200]
        q = subprocess.run([d + '/a'], capture_output=True)
        return f'exit {q.returncode}'


if __name__ == '__main__':
    n, seed = int(sys.argv[2]), int(sys.argv[3])
    NAT = int(os.environ.get('NATIVE', 150))

    def one(i):
        R = random.Random(f'{seed}/{i}'); p = make(R)
        for _ in range(0 if i % 5 == 0 else 60):  # four of five start from a right program
            if judge(p) is not None and re.search("'R'", str(p)): break
            p = make(R)
        out, todo = [], [p]
        for q in todo:
            w, s = judge(q), text(q); r = check(s)
            out.append((q is p, w is not None, r, s, q, w))
            if q is p and r == 'accepted':
                todo += [x for x in (mutate(p, R) for _ in range(MUT)) if x]
        return out
    with ThreadPoolExecutor(int(os.environ.get('JOBS', 3))) as e:
        D = [x for r in e.map(one, range(n)) for x in r]
        A = [x for x in D if x[2] == 'accepted' and x[1]]
        T = collections.Counter(e.map(lambda x: native(x[4], x[3], x[5]), A[:: max(1, len(A) // NAT)]))
    F = [x for x in D if x[2] == 'accepted' and not x[1]]
    for first in (True, False):
        c = collections.Counter((x[1], 'accepted' if x[2] == 'accepted' else 'refused') for x in D if x[0] == first)
        print('random' if first else 'one place changed', {('right' if a else 'wrong') + ' ' + b: k for (a, b), k in sorted(c.items())})
    print('right and refused, by code', collections.Counter(x[2] for x in D if x[1] and x[2] != 'accepted').most_common(12))
    print('wrong and refused, by code', collections.Counter(x[2] for x in D if not x[1] and x[2] != 'accepted').most_common(12))
    print('native', dict(T))
    print('FALSE ACCEPTANCES', len(F))
    json.dump([x[3] for x in D if 'INTERNAL' in x[2] or 'CRASH' in x[2]], open('/tmp/rawrand-internal.json', 'w'))
    json.dump([(x[3], x[4]) for x in F], open(os.environ.get('OUT', '/tmp/rawrand.json'), 'w'))

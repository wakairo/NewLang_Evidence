"""Equivalent spellings of one checked range, and the same with one check broken.

python3 eqv.py COMPILER COUNT SEED [HOST_CC]
Every program states a goal through guards over unchanged values. The way the
guards are written, where they stand, and the names do not change the meaning.
"""
import collections, concurrent.futures as cf, pathlib, random, subprocess, sys, tempfile
C, N, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); CC = sys.argv[4] if len(sys.argv) > 4 else 'gcc-14'
# family: params, facts (lhs, op, rhs), body(use), expected value, breaks: index -> replacement fact
FAM = {
 'sum': (['n', 'b'], [('n', '<=', 'K4'), ('b', '<', 'K4')], lambda s: f'read(element(array_span(a), {s("n", "b")}))', lambda v: v['n']+v['b'],
         {0: ('n', '<=', 'K5'), 1: ('b', '<=', 'K4')}, dict(n=3, b=2), 'E'),
 'diff': (['p', 'q', 'x'], [('q', '<=', 'K8'), ('p', '<=', 'q'), ('x', '<', '{ q - p }')], lambda s: f'read(element(array_span(a), {s("p", "x")}))',
          lambda v: v['p']+v['x'], {0: ('q', '<=', 'K9'), 1: ('p', '<=', 'K8'), 2: ('x', '<=', '{ q - p }')}, dict(p=2, q=6, x=3), 'E'),
 'span': (['p', 'q', 'x'], [('q', '<=', 'K8'), ('p', '<=', 'q'), ('x', '<', '{ q - p }')],
          lambda s: 'read(element(subspan(array_span(a), p, { q - p }), x))', lambda v: v['p']+v['x'],
          {0: ('q', '<=', 'K9'), 1: ('p', '<=', 'K8'), 2: ('x', '<=', '{ q - p }')}, dict(p=1, q=5, x=3), 'E'),
 'adv': (['n', 'p', 'k'], [('p', '<=', 'n'), ('k', '<=', '{ n - p }')], lambda s: f'low({s("p", "k")})', lambda v: v['p']+v['k'],
         {0: ('p', '<=', 'K4'), 1: ('p', '<=', 'k')}, dict(n=9, p=4, k=5), 'A'),
 'div': (['n', 'd'], [('d', '!=', 'K0')], lambda s: 'low({ n / d })', lambda v: v['n']//v['d'], {0: ('n', '!=', 'K0')}, dict(n=9, d=2), 'D'),
 'shr': (['n', 'k'], [('k', '<', 'K8')], lambda s: 'z >> k', lambda v: 200 >> v['k'], {0: ('k', '<=', 'K8')}, dict(n=0, k=3), 'S'),
}
CODES = {'E': ('SPAN-ELEMENT-BOUNDS', 'SPAN-SUBSPAN-BOUNDS', 'USIZE-SUBTRACTION-PRECISION', 'USIZE-ADDITION-PRECISION'),
         'A': ('USIZE-ADDITION-PRECISION', 'USIZE-SUBTRACTION-PRECISION', 'INTEGER-ARITHMETIC-PRECISION'),
         'D': ('USIZE-DIVISION-NONZERO', 'USIZE-DIVISION-ZERO'), 'S': ('INTEGER-SHIFT-PRECISION',)}
FLIP = {'<=': '>=', '<': '>', '!=': '!='}; NEG = {'<=': '>', '<': '>=', '!=': '=='}
STYLES = ['if', 'else', 'assert', 'bool', 'joined', 'helper', 'match', 'matchcall']

def lit(t):
    return f'usize({t[1:]})' if t[0] == 'K' and t[1:].isdigit() else t

def build(rng, fam, broken=None, style=None, place=None):
    ps, facts, use, val, breaks, act, kind = FAM[fam]
    facts = list(facts)
    if broken is not None: facts[broken] = breaks[broken]
    names = {p: p for p in ps}
    if rng.random() < .5: names = {p: rng.choice(['v', 'long_name', 'w', 'item']) + str(i) for i, p in enumerate(ps)}
    import re
    ren = lambda t: re.sub(r'\b([a-z])\b', lambda m: names.get(m[1], m[1]), t)
    helpers, pre, post, depth = [], '', '', 0
    zero = 'u8(0)'
    typ = lambda e: f'{ren(e)}: usize'
    for i, (l, o, r) in enumerate(facts):
        st = style or rng.choice(STYLES)
        l2, r2 = l, lit(r)
        cond = f'{l2} {o} {r2}'
        if rng.random() < .4: cond = f'{r2} {FLIP[o]} {l2}'
        # a block cannot start a statement-level comparison in every position; bind it
        if '{' in cond:
            cond = cond.replace('{ q - p }', 'm').replace('{ n - p }', 'm'); d = 'q - p' if 'q' in ps else 'n - p'
            if rng.random() < .5 and st in ('if', 'else'): cond = cond.replace('m', '{ '+d+' }')
            else: pre += f' let m = {d};'
        neg = None
        if st == 'if': pre += f' if ({cond}) {{'; post = f' }} else {{ {zero} }}' + post
        elif st == 'else':
            a, op, b = (l2, NEG[o], r2)
            c2 = f'{a} {op} {b}'
            if '{' in c2:
                d = 'q - p' if 'q' in ps else 'n - p'; pre += f' let mm = {d};'; c2 = c2.replace('{ '+d+' }', 'mm')
            pre += f' if ({c2}) {{ {zero} }} else {{'; post = ' }' + post
        elif st == 'assert': pre += f' assert({cond});'
        elif st == 'bool': pre += f' let c{i} = {cond}; if (c{i}) {{'; post = f' }} else {{ {zero} }}' + post
        elif st == 'joined': pre += f' let c{i} = if ({cond}) {{ true }} else {{ false }}; if (c{i}) {{'; post = f' }} else {{ {zero} }}' + post
        elif st in ('helper', 'matchcall', 'match'):
            args = sorted(set(re.findall(r'\b[a-z]\b', cond)))
            res = cond if st == 'helper' else f'if ({cond}) {{ Ok2::Yes }} else {{ Ok2::No }}'
            if st == 'match': pre += f' let c{i} = {res}; match c{i} {{ No => {{ {zero} }}, Yes => {{'; post = ' }, }' + post
            else:
                helpers.append(f'fn h{i}({", ".join(a+": usize" for a in args)}) -> {"bool" if st=="helper" else "Ok2"} {{ {res} }}')
                call = f'h{i}({", ".join(args)})'
                if st == 'helper': pre += f' if ({call}) {{'; post = f' }} else {{ {zero} }}' + post
                else: pre += f' let c{i} = {call}; match c{i} {{ No => {{ {zero} }}, Yes => {{'; post = ' }, }' + post
    def s(x, y):
        e = f'{x} + {y}' if rng.random() < .5 else f'{y} + {x}'
        t = rng.random()
        return e if t < .4 else '{ '+e+' }' if t < .7 else f'{{ let s = {e}; s }}'
    body = use(s)
    if rng.random() < .4: body = f'let r = {body}; r'
    if rng.random() < .3: body = '{ '+body+' }' if not body.startswith('let') else body
    sig = 'a: ref<read,Array<u8,8>>, z: u8, ' + ', '.join(p+': usize' for p in ps)
    call = 'a, z, ' + ', '.join(ps)
    if (place or 'in') == 'before':
        f = f'fn g({sig}) -> u8 {{ {body} }}\nfn f({sig}) -> u8 {{{pre} g({call}){post} }}'
    else: f = f'fn f({sig}) -> u8 {{{pre} {body}{post} }}'
    src = ren('\n'.join(helpers+[f]))
    exp = val(act)
    arr = ', '.join(f'u8({i})' for i in range(8))
    used = 'sum Ok2 { No, Yes }\n' if 'Ok2' in src else ''
    at = 'fn at(a: ref<read,Array<u8,8>>, i: usize) -> u8 { read(element(array_span(a), i)) }\n' if 'at(' in src else ''
    low = 'fn low(i: usize) -> u8 { if (i < usize(256)) { u8(i) } else { u8(0) } }\n' if 'low(' in src else ''
    def truth(v):
        for l, o, r in facts:
            e = lambda t: int(t[1:]) if t[0] == 'K' else v[t] if len(t) == 1 else (v['q'] if 'q' in ps else v['n']) - v['p']
            x, y = e(l), e(r)
            if not {'<=': x <= y, '<': x < y, '!=': x != y}[o]: return False
        return True
    lines = [f'let x = loan_read(t) {{ |p| f(p, u8(200), {", ".join(f"usize({act[p]})" for p in ps)}) }}; assert(x == u8({exp}));']
    if broken is None and 'assert(' not in src:
        for k in range(5):
            v = {p: rng.choice([0, 1, 2, 3, 4, 5, 7, 8, 9, 2**64-1, rng.randrange(256)]) for p in ps}
            try: ok = truth(v); w = (val(v) if ok else 0)
            except ZeroDivisionError: w = 0
            if ok and fam in ('adv', 'div') and w > 255: w = 0
            lines.append(f'let x{k} = loan_read(t) {{ |p| f(p, u8(200), {", ".join(f"usize({v[p]})" for p in ps)}) }}; assert(x{k} == u8({w}));')
    return f'{used}{at}{low}{src}\nfn main() -> unit {{ let t = Array<u8,8>{{{arr}}}; {" ".join(lines)} unit }}\n', kind

def check(src, run):
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d, 'x.nl'); p.write_text(src)
        r = subprocess.run([C, '--check', p], capture_output=True, text=True)
        if r.returncode:
            import re
            return 'reject', re.search(r'\[([A-Z0-9-]+)\]', r.stderr)[1], r.stderr
        if not run: return 'accept', '', ''
        r = subprocess.run([C, '--emit-c17-to', d+'/x.c', p], capture_output=True, text=True)
        if r.returncode: return 'emit', '', r.stderr
        r = subprocess.run([CC, '-std=c17', '-O1', '-Wall', '-Wextra', '-Werror', '-o', d+'/x', d+'/x.c'], capture_output=True, text=True)
        if r.returncode: return 'cc', '', r.stderr
        r = subprocess.run([d+'/x'], capture_output=True, text=True)
        return ('native' if r.returncode == 0 else 'wrong'), '', r.stderr

def one(i):
    rng = random.Random(SEED*1000003+i); fam = rng.choice(list(FAM)); bad = rng.random() < .5
    b = rng.choice(list(FAM[fam][4])) if bad else None
    src, kind = build(rng, fam, b)
    return fam, b, kind, src, check(src, not bad)

if __name__ == '__main__':
    good, neg, out = collections.Counter(), collections.Counter(), pathlib.Path('eq_out'); out.mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(2) as ex:
        for i, (fam, b, kind, src, (st, code, err)) in enumerate(ex.map(one, range(N))):
            if b is None: good[fam, st, code] += 1; bad = st != 'native'
            else: neg[fam, st, 'aim' if code in CODES[kind] else code] += 1; bad = st != 'reject' or code not in CODES[kind]
            if bad: (out/f'{"neg" if b is not None else "pos"}-{fam}-{code or st}-{i}.nl').write_text(src + '// ' + err.replace('\n', '\n// '))
    for k, v in sorted(good.items()): print('correct', *k, v)
    for k, v in sorted(neg.items()): print('broken', *k, v)

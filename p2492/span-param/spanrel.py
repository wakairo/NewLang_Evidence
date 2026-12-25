"""The span form of p2493/relations/relfuzz.py: the length is that of a span parameter.
Random programs that carry relations between integers through products, sums, joins,
loop results and calls. An accepted program is evaluated here, without the compiler, on
many inputs. Any access or difference out of range is a false acceptance.

python3 relfuzz.py COMPILER COUNT SEED [BASELINE]
"""
import collections, concurrent.futures as cf, pathlib, random, re, subprocess, sys, tempfile
C, N, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
BASE = sys.argv[4] if len(sys.argv) > 4 else None
MAX, SIZE = 2**64-1, 6
class Bad(Exception): pass

# numbers: ('c',k) ('v',x) ('f',s,field) ; differences ('-',a,b) are guarded or not
class G:
    def __init__(g, r): g.r = r; g.k = 0; g.types = []; g.fns = []
    def new(g, p): g.k += 1; return f'{p}{g.k}'
    def num(g, e, near=True):
        r = g.r.random()
        if r < .12: return ('c', g.r.choice([0, 0, 1, 2, SIZE-1, SIZE]))
        if r < .20 and e['S']:
            s, t = g.r.choice(e['S']); return ('f', s, g.r.choice(t))
        return ('v', g.r.choice(e['n'][-6:] if g.r.random() < .6 else e['n']))
    def rel(g, e):  # a number that often is SIZE - off, with that off
        if e['rel'] and g.r.random() < .85:
            x = g.r.choice(sorted(e['rel'][-5:])); return ('v', x[0]), ('v', x[1])
        return g.num(e), g.num(e)
    def cond(g, e):
        if g.r.random() < .5: return ('bv', g.r.choice(['c', 'd']))
        return ('cmp', g.r.choice(['<', '<=', '>', '>=', '==', '!=']), g.num(e), g.num(e))
    def alt(g, e, x, off):  # the value of another edge
        r = g.r.random()
        if r < .40: return ('c', 0)
        if r < .60: return x
        if r < .70: return ('c', g.r.choice([1, SIZE]))
        if r < .80: return off
        return g.num(e)
    def ctor(g, e, x): return g.r.choice([('A', x), ('A', x), ('K', x), ('N',)])
    def tail(g, e, d):  # a sum value
        r = g.r.random()
        if d and r < .35: return ('if', g.cond(e), g.tail(e, d-1), g.tail(e, d-1))
        if e['O'] and r < .5: return ('o', g.r.choice(e['O'])[0])
        x, off = g.rel(e); r = g.r.random()
        if d and r < .4: a, b = ('A', 'K') if g.r.random() < .7 else ('K', 'A'); return ('if', g.cond(e), (a, x), (b, g.alt(e, x, off)))
        return g.ctor(e, x if r < .8 else g.alt(e, x, off))
    def chain(g):
        """SIZE - off goes through one to three carriers to its use. One edge or part can be wrong."""
        off, z = ('v', 'p'), ('v', g.r.choice(['q', 'r'])); e = {'n': ['p', 'q', 'r'], 'S': [], 'O': [], 'rel': []}
        x = ('v', 'n0'); out = [('guard', ('cmp', '<=', off, ('c', SIZE))), ('let', 'n0', ('-', ('c', SIZE), off))]
        def alt():
            r = g.r.random(); return ('c', 0) if r < .5 else x if r < .7 else z if r < .85 else ('c', g.r.choice([1, SIZE])) if r < .95 else off
        def sw(*l):
            l = list(l); g.r.random() < .5 and l.reverse(); return l
        for _ in range(g.r.randint(1, 3)):
            k, y = g.r.choice(['prod', 'sum', 'sum', 'sum', 'pick', 'loop', 'nest']), g.new('n')
            if k == 'prod':
                s, a, b = g.new('s'), g.new('a'), g.new('b'); g.types.append((s, a, b)); u, w = sw(x, alt())
                out.append(('mk', s, a, b, u, w) if g.r.random() < .6 else ('mkif', s, a, b, u, w, g.cond(e), *(sw(alt(), alt()) if g.r.random() < .5 else (u, w))))
                q = g.r.random()
                if q < .2: out.append(('set', s, g.r.choice([a, b]), alt()))
                elif q < .3: out.append(('cset', g.cond(e), s, g.r.choice([a, b]), alt()))
                elif q < .4: out.append(('lset', s, g.r.choice([a, b]), alt(), 1))
                out.append(('un', s, s, a, b)); x = ('v', a if u == x else b) if g.r.random() < .8 else ('v', g.r.choice([a, b]))
            elif k in ('sum', 'nest'):
                o = g.new('o'); A, K = sw('A', 'K'); vs = [(A, x), (K, alt()), ('N',), (A, x), (A, alt())]
                pick = lambda: g.r.choice(vs)
                t = ('if', g.cond(e), pick(), pick()) if k == 'sum' else ('if', g.cond(e), pick(), ('if', g.cond(e), pick(), pick()))
                if k == 'nest' and g.r.random() < .5: o1 = g.new('o'); out.append(('sum', o1, t[3])); t = (*t[:3], ('o', o1))
                out.append(('sum', o, t)); u, w = g.new('x'), g.new('y')
                out.append(('mval', y, o, u, w, g.r.choice([('v', w), ('v', w), ('c', 0)]), ('c', 0)) if A == 'A' or g.r.random() < .3 else ('mval2', y, o, u, w, ('c', 0))); x = ('v', y)
            elif k == 'pick': out.append(('pick', y, g.cond(e), *sw(x, alt()))); x = ('v', y)
            else:
                bs = [(g.cond(e), v) for v in sw(x, *([alt()] if g.r.random() < .7 else []))]
                out.append(('loop', y, g.new('i'), g.new('l'), z, g.r.choice([1, 2]), z, bs, None)); x = ('v', y)
        return out + [('use', z if g.r.random() < .5 else ('v', 'w'), x, off, '<')]
    def block(g, e, depth, n):
        e = {k: list(v) for k, v in e.items()}; out = []
        def add(x, off): e['n'].append(x); (off and off[0] == 'v' and e['rel'].append((x, off[1])))
        for _ in range(n):
            r = g.r.random()
            if r < .17 or not e['rel']:
                off = ('v', g.r.choice(e['n'])); x = g.new('n')
                if g.r.random() < .93: out.append(('guard', ('cmp', '<=', off, ('c', SIZE))))
                out.append(('let', x, ('-', ('c', SIZE if g.r.random() < .9 else SIZE-1), off))); add(x, off)
            elif r < .21: x = g.new('n'); y, off = g.rel(e); out.append(('let', x, y)); add(x, off)
            elif r < .35:   # product in, maybe changed, out
                s, a, b = g.new('s'), g.new('a'), g.new('b'); y, off = g.rel(e); z = g.num(e)
                if g.r.random() < .3: y, z = z, y
                call = g.r.random() < .15
                g.types.append((s, a, b))
                if call: g.fns.append(s); out.append(('call', s, a, b, y, z if g.r.random() < .5 else y, g.cond(e)))
                elif g.r.random() < .25: out.append(('mkif', s, a, b, y, z, g.cond(e), g.alt(e, y, off), z))
                else: out.append(('mk', s, a, b, y, z))
                src = s
                for _ in range(g.r.randint(0, 2)):
                    q = g.r.random()
                    if q < .35: t = g.new('t'); out.append(('cp', t, src)); src = t if g.r.random() < .7 else src
                    elif q < .6: out.append(('set', src, g.r.choice([a, b]), g.num(e)))
                    elif q < .75: out.append(('cset', g.cond(e), src, g.r.choice([a, b]), g.num(e)))
                    elif q < .9: out.append(('lset', src, g.r.choice([a, b]), g.num(e), g.r.choice([1, 2])))
                if g.r.random() < .8: out.append(('un', src, s, a, b)); add(a, off); add(b, off if g.r.random() < .3 else None)
                else: e['S'].append((src, (a, b)))
            elif r < .45: o = g.new('o'); out.append(('sum', o, g.tail(e, 2))); e['O'].append((o,))
            elif r < .60 and e['O']:
                o = g.r.choice(e['O'][-2:])[0]; x, y = g.new('x'), g.new('y')
                off = g.rel(e)[1]
                if depth and g.r.random() < .6:
                    e1 = {k: list(v) for k, v in e.items()}; e1['n'].append(x); e1['rel'] += [(x, off[1])] if off[0] == 'v' else []
                    e2 = {k: list(v) for k, v in e.items()}; e2['n'].append(y); e2['rel'] += [(y, off[1])] if off[0] == 'v' else []
                    out.append(('match', o, x, g.block(e1, depth-1, g.r.randint(1, 2)), y, g.block(e2, depth-1, g.r.randint(1, 2))))
                else:
                    z = g.new('n'); out.append(('mval', z, o, x, y, g.r.random() < .7 and ('v', y) or ('c', 0), g.alt(e, ('c', 0), off))); add(z, off)
            elif r < .70:
                z = g.new('n'); x, off = g.rel(e)
                p, q = x, g.alt(e, x, off)
                if g.r.random() < .5: p, q = q, p
                out.append(('pick', z, g.cond(e), p, q)); add(z, off)
            elif r < .80:
                z, i, l = g.new('n'), g.new('i'), g.new('l'); x, off = g.rel(e)
                e2 = {k: list(v) for k, v in e.items()}; e2['n'] += [i, l]
                bs = [x] + [g.alt(e2, x, off) for _ in range(g.r.randint(0, 2))]; g.r.shuffle(bs)
                w = g.r.random() < .3 and e['S'] and g.r.choice(e['S'])
                out.append(('loop', z, i, l, g.num(e), g.r.choice([1, 2, 3]), g.num(e2), [(g.cond(e2), b) for b in bs],
                            (w[0], g.r.choice(w[1]), g.num(e2)) if w else None)); add(z, off)
            else:
                v, off = g.rel(e); i = g.num(e)
                out.append(('use', i, v if g.r.random() < .93 else ('c', SIZE), off, '<' if g.r.random() < .95 else '<='))
        return out

def n(x): return 'len(t)' if x == ('c', SIZE) else f'usize({x[1]})' if x[0] == 'c' else x[1] if x[0] == 'v' else f'{x[1]}@{x[2]}' if x[0] == 'f' else f'{n(x[1])} - {n(x[2])}'
def cn(c): return c[1] if c[0] == 'bv' else f'{n(c[2])} {c[1]} {n(c[3])}'
def tl(t):
    if t[0] == 'if': return f'if ({cn(t[1])}) {{ {tl(t[2])} }} else {{ {tl(t[3])} }}'
    return t[1] if t[0] == 'o' else f'E::{t[0]}' + (f'({n(t[1])})' if len(t) > 1 else '')
def T(b, i):
    p, o = '    '*i, ''
    for k, t in enumerate(b):
        z = t[0]
        if z == 'guard': return o + f'{p}if ({cn(t[1])}) {{\n{T(b[k+1:], i+1)}{p}}} else {{ unit }}\n'
        if z == 'let': o += f'{p}let {t[1]} = {n(t[2])};\n'
        elif z == 'mk': o += f'{p}let {t[1]} = T{t[1]} {{ {t[2]}: {n(t[4])}, {t[3]}: {n(t[5])} }};\n'
        elif z == 'mkif': o += f'{p}let {t[1]} = if ({cn(t[6])}) {{ T{t[1]} {{ {t[2]}: {n(t[4])}, {t[3]}: {n(t[5])} }} }} else {{ T{t[1]} {{ {t[2]}: {n(t[7])}, {t[3]}: {n(t[8])} }} }};\n'
        elif z == 'call': o += f'{p}let {t[1]} = f{t[1]}({n(t[4])}, {n(t[5])}, {cn(t[6])});\n'
        elif z == 'cp': o += f'{p}let {t[1]} = {t[2]};\n'
        elif z == 'set': o += f'{p}loan_write({t[1]}@{t[2]}) {{ |z| store(z, {n(t[3])}) }};\n'
        elif z == 'cset': o += f'{p}if ({cn(t[1])}) {{ loan_write({t[2]}@{t[3]}) {{ |z| store(z, {n(t[4])}) }} }} else {{ unit }};\n'
        elif z == 'lset': o += f'{p}loop (z = usize(0)) {{ if (z < usize({t[4]})) {{ loan_write({t[1]}@{t[2]}) {{ |y| store(y, {n(t[3])}) }}; continue(z + usize(1)); }} else {{ break unit; }} }};\n'
        elif z == 'un': o += f'{p}let T{t[2]} {{ {t[3]}, {t[4]} }} = {t[1]};\n'
        elif z == 'sum': o += f'{p}let {t[1]} = {tl(t[2])};\n'
        elif z == 'match': o += f'{p}match {t[1]} {{\n{p}  A({t[2]}) => {{\n{T(t[3], i+1)}{p}  }},\n{p}  K({t[4]}) => {{\n{T(t[5], i+1)}{p}  }},\n{p}  N => {{ unit }},\n{p}}};\n'
        elif z == 'mval': o += f'{p}let {t[1]} = match {t[2]} {{ A({t[3]}) => {{ {t[3]} }}, K({t[4]}) => {{ {n(t[5])} }}, N => {{ {n(t[6])} }}, }};\n'
        elif z == 'mval2': o += f'{p}let {t[1]} = match {t[2]} {{ A({t[3]}) => {{ {n(t[5])} }}, K({t[4]}) => {{ {t[4]} }}, N => {{ usize(0) }}, }};\n'
        elif z == 'pick': o += f'{p}let {t[1]} = if ({cn(t[2])}) {{ {n(t[3])} }} else {{ {n(t[4])} }};\n'
        elif z == 'loop':
            _, x, a, l, st, m, nx, bs, w = t; q = f'break {n(bs[-1][1])};'
            for c, v in reversed(bs[:-1]): q = f'if ({cn(c)}) {{ break {n(v)}; }} else {{ {q} }}'
            s = f'loan_write({w[0]}@{w[1]}) {{ |z| store(z, {n(w[2])}) }}; ' if w else ''
            o += f'{p}let {x} = loop ({a} = usize(0), {l} = {n(st)}) {{ if ({a} < usize({m})) {{ {s}continue({a} + usize(1), {n(nx)}); }} else {{ {q} }} }};\n'
        elif z == 'use':
            o += f'{p}if ({n(t[1])} {t[4]} {n(t[2])}) {{ see(read(element(t, {n(t[3])} + {n(t[1])}))) }} else {{ unit }};\n'
    return o + p + 'unit\n'
def ev(b, v):
    def m(x):
        if x[0] == 'c': return LEN[0] if x[1] == SIZE else x[1]
        if x[0] == 'v': return v[x[1]]
        if x[0] == 'f': return v[x[1]][x[2]]
        r = m(x[1]) - m(x[2])
        if r < 0: raise Bad(x)
        return r
    def c(x):
        if x[0] == 'bv': return v[x[1]]
        a, d = m(x[2]), m(x[3]); return {'<': a < d, '<=': a <= d, '>': a > d, '>=': a >= d, '!=': a != d, '==': a == d}[x[1]]
    def tail(t): return tail(t[2] if c(t[1]) else t[3]) if t[0] == 'if' else v[t[1]] if t[0] == 'o' else (t[0], *(m(x) for x in t[1:]))
    for t in b:
        z = t[0]
        if z == 'guard':
            if not c(t[1]): return
        elif z == 'let': v[t[1]] = m(t[2])
        elif z == 'mk': v[t[1]] = {t[2]: m(t[4]), t[3]: m(t[5])}
        elif z == 'mkif': v[t[1]] = {t[2]: m(t[4]), t[3]: m(t[5])} if c(t[6]) else {t[2]: m(t[7]), t[3]: m(t[8])}
        elif z == 'call': a, d = m(t[4]), m(t[5]); v[t[1]] = {t[2]: a, t[3]: d} if c(t[6]) else {t[2]: d, t[3]: a}
        elif z == 'cp': v[t[1]] = dict(v[t[2]])
        elif z == 'set': v[t[1]][t[2]] = m(t[3])
        elif z == 'cset':
            if c(t[1]): v[t[2]][t[3]] = m(t[4])
        elif z == 'lset':
            for _ in range(t[4]): v[t[1]][t[2]] = m(t[3])
        elif z == 'un': v[t[3]], v[t[4]] = v[t[1]][t[3]], v[t[1]][t[4]]
        elif z == 'sum': v[t[1]] = tail(t[2])
        elif z == 'match':
            o = v[t[1]]
            if o[0] == 'A': v[t[2]] = o[1]; ev(t[3], v)
            elif o[0] == 'K': v[t[4]] = o[1]; ev(t[5], v)
        elif z == 'mval':
            o = v[t[2]]
            if o[0] == 'A': v[t[1]] = o[1]
            elif o[0] == 'K': v[t[4]] = o[1]; v[t[1]] = m(t[5])
            else: v[t[1]] = m(t[6])
        elif z == 'mval2': o = v[t[2]]; v[t[1]] = o[1] if o[0] == 'K' else m(t[5]) if o[0] == 'A' else 0
        elif z == 'pick': v[t[1]] = m(t[3]) if c(t[2]) else m(t[4])
        elif z == 'loop':
            _, x, a, l, st, k, nx, bs, w = t; i, y = 0, m(st)
            while True:
                v[a], v[l] = i, y
                if i < k:
                    if w: v[w[0]][w[1]] = m(w[2])
                    i, y = i+1, m(nx); continue
                for q, e in bs[:-1]:
                    if c(q): v[x] = m(e); break
                else: v[x] = m(bs[-1][1])
                break
        elif z == 'use':
            a, d = m(t[1]), m(t[2])
            if (a < d if t[4] == '<' else a <= d):
                if m(t[3]) + a >= LEN[0]: raise Bad(t)
                HIT[0] += 1; LIVE.add(id(t))
LEN = [SIZE]; HIT = [0]; LIVE = set()
PS = ['p', 'q', 'r', 'w']
def uses(b): return sum(1 if t[0] == 'use' else uses(t[3])+uses(t[5]) if t[0] == 'match' else 0 for t in b)
def check(comp, p):
    q = subprocess.run([comp, '--check', p], capture_output=True, text=True)
    return '' if q.returncode == 0 else (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or [0, 'CRASH '+str(q.returncode)])[1], q.stderr
def program(i):
    r = random.Random(SEED*1000003+i); g = G(r)
    b = g.block({'n': PS[:], 'S': [], 'O': [], 'rel': []}, 2, r.randint(3, 7)) if r.random() < .3 else g.chain()
    v, off = g.rel({'n': PS, 'S': [], 'O': [], 'rel': []})
    src = 'sum E { A(usize), K(usize), N }\n' + ''.join(f'struct T{s} {{ {a}: usize, {d}: usize }}\n' for s, a, d in g.types)
    src += ''.join(f'fn f{s}(x: usize, y: usize, c: bool) -> T{s} {{ if (c) {{ T{s} {{ {a}: x, {d}: y }} }} else {{ T{s} {{ {a}: y, {d}: x }} }} }}\n' for s, a, d in g.types if s in g.fns)
    src += 'fn see(x: u8) -> unit { unit }\n' + 'fn f(t: span<read,u8>, ' + ', '.join(x+': usize' for x in PS) + f', c: bool, d: bool) -> unit {{\n{T(b, 1)}}}\nfn main() -> unit {{ unit }}\n'
    return src, b
def one(i):
    src, b = program(i)
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d, 'x.nl'); p.write_text(src); code, err = check(C, p); old = check(BASE, p)[0] if BASE else None
    wrong, rr = None, random.Random(i); HIT[0] = 0; LIVE.clear()
    for _ in range(300):
        LEN[0] = rr.choice([0, 1, 2, 4, 5, 6, 7, 9])
        v = {x: rr.choice([0, 1, 2, 3, 4, 5, 6, 7, MAX]) for x in PS}; v['c'], v['d'] = rr.random() < .5, rr.random() < .5; s = dict(v)
        try: ev(b, v)
        except Bad as e: wrong = (LEN[0], s, e.args[0]); break
    return src, code, wrong, err, uses(b), old, HIT[0], len(LIVE) == uses(b)
if __name__ == '__main__':
    t = collections.Counter(); out = pathlib.Path('/tmp/w/spanrel_out'); out.mkdir(exist_ok=True); u = new = lost = hit = 0
    with cf.ProcessPoolExecutor(4) as ex:
        for i, (src, code, wrong, err, k, old, h, live) in enumerate(ex.map(one, range(N), chunksize=20)):
            key = ('wrong' if wrong else 'fine', code or 'ACCEPT'); t[key] += 1
            if not code: u += k; hit += h > 0; new += bool(old)
            lost += bool(code) and old == '' and live
            if key == ('wrong', 'ACCEPT') or 'CRASH' in code or 'INTERNAL' in code or (key[0] == 'fine' and code and t[key] <= 8 and live) or code[:2] in ('P5', 'P1', 'P3', 'P6') or bool(code) and old == '' and live:
                (out/f'{key[0]}-{code or "ACCEPT"}-{i}.nl').write_text(src+f'// {wrong}\n// '+err.replace('\n', '\n// '))
    for k, v in sorted(t.items()): print(*k, v)
    print('uses in accepted', u, '| accepted that reach a use', hit, '| newly accepted', new, '| lost with every use live', lost)

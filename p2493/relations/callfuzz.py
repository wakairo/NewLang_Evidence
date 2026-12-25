"""Random programs that use the results of functions: arms that alone establish a relation, early
returns, two calls of one function with other actuals, and calls through a second function.
An accepted program is evaluated here, without the compiler, on many inputs.

python3 callfuzz.py COMPILER COUNT SEED [BASELINE]
"""
import collections, concurrent.futures as cf, pathlib, random, re, subprocess, sys, tempfile
C, N, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
BASE = sys.argv[4] if len(sys.argv) > 4 else None
SIZE, MAX = 6, 2**64-1
class Bad(Exception): pass
class Ret(Exception): pass
class G:
    def __init__(g, r): g.r = r; g.k = 0; g.fns = {}
    def new(g, p): g.k += 1; return f'{p}{g.k}'
    def num(g, e): return ('c', g.r.choice([0, 0, 1, SIZE])) if g.r.random() < .25 else ('v', g.r.choice(e))
    def cond(g, e): return ('b', g.r.choice('cd')) if g.r.random() < .4 else ('cmp', g.r.choice(['<', '<=', '>', '>=', '!=', '==']), g.num(e), g.num(e))
    def tail(g, e, sum_, depth):
        """One result of a helper: often SIZE - x, checked on its own path."""
        r = g.r.random()
        if depth and r < .4: return ('if', g.cond(e), g.tail(e, sum_, depth-1), g.tail(e, sum_, depth-1))
        if r < .75:
            x = ('v', g.r.choice(e)); good = ('-', ('c', SIZE), x)
            good, other = (('A', good) if sum_ else good), g.leaf(e, sum_)
            return ('if', ('cmp', '<=', x, ('c', SIZE)), good, other)
        if r < .85:
            x, y = ('v', g.r.choice(e)), g.num(e); q = (g.r.choice('/%'), x, y)
            return ('if', ('cmp', '!=', y, ('c', 0)), ('A', q) if sum_ else q, g.leaf(e, sum_))
        return g.leaf(e, sum_)
    def leaf(g, e, sum_):
        x = g.num(e) if g.r.random() < .5 else ('c', 0)
        return g.r.choice([('A', x), ('K', x), ('K', x), ('N',)]) if sum_ else x
    def fn(g, level, sum_):
        """Statements, then a result. The body can return early or call the function below."""
        n = g.new('g'); ps = [g.new('a') for _ in range(3)]; e, b = list(ps), []
        for _ in range(g.r.choice([0, 0, 1, 2])):
            r = g.r.random()
            if r < .4: b.append(('ret', g.cond(e), g.leaf(e, sum_)))
            elif r < .6: x = g.new('l'); b.append(('let', x, g.tail(e, False, 1))); e.append(x)
            elif r < .7: b.append(('chk', ('cmp', g.r.choice(['<', '<=']), g.num(e), g.num(e)), g.leaf(e, sum_)))
        if level and g.r.random() < .6:
            h = g.fn(level-1, sum_) if g.r.random() < .5 or sum_ else g.fn(level-1, False)
            t = ('call', h, [g.num(e) for _ in range(3)])
            if g.r.random() < .4: t = ('if', g.cond(e), t, g.leaf(e, sum_))
        else: t = g.tail(e, sum_, 1)
        g.fns[n] = (n, ps, b, t, sum_); return n
    def program(g):
        e = ['p', 'q', 'r']; b = [('guard', ('cmp', '<=', ('v', 'p'), ('c', SIZE)))]; got = []
        if g.r.random() < .3: b.append(('guard', ('cmp', '<=', ('v', 'q'), ('c', SIZE))))
        f = None
        for _ in range(g.r.randint(1, 3)):
            if f is None or g.r.random() < .5: f = g.fn(g.r.choice([0, 1, 2]), g.r.random() < .4)
            args = [('v', 'p') if g.r.random() < .5 else g.num(e) for _ in range(3)]
            x = g.new('n'); got.append(x)
            if g.fns[f][4]: o, y, z = g.new('o'), g.new('y'), g.new('z'); b.append(('take', x, o, f, args, y, z, g.r.choice([('c', 0), ('v', z), ('v', z)])))
            else: b.append(('let', x, ('call', f, args)))
            if g.r.random() < .15: y = g.new('n'); b.append(('let', y, ('if', g.cond(e), ('v', x), ('c', 0)))); got.append(y)
            e.append(x)
        x = ('v', g.r.choice(got)); i = ('v', g.r.choice(['q', 'r'])); r = g.r.random()
        if r < .7: b += [('guard', ('cmp', '<', i, x)), ('use', ('+', ('v', 'p'), i))]
        elif r < .85: b += [('guard', ('cmp', '<=', x, ('v', g.r.choice(e)))), ('use', ('v', g.r.choice(e)))]
        else: b += [('guard', ('cmp', '<=', x, ('v', g.r.choice(e)))), ('let', g.new('w'), ('-', ('v', g.r.choice(e)), ('c', 1)))]
        return b
def n(x):
    if x[0] == 'c': return f'usize({x[1]})'
    if x[0] == 'v': return x[1]
    if x[0] == 'if': return f'if ({cn(x[1])}) {{ {n(x[2])} }} else {{ {n(x[3])} }}'
    if x[0] == 'call': return f'{x[1]}({", ".join(map(n, x[2]))}, c, d)'
    if x[0] == 'N': return 'E::N'
    if x[0] in 'AK': return f'E::{x[0]}({n(x[1])})'
    return f'{n(x[1])} {x[0]} {n(x[2])}'
def cn(c): return c[1] if c[0] == 'b' else f'{n(c[2])} {c[1]} {n(c[3])}'
def helper(f):
    m, ps, b, t, s = f; o = ''
    for x in b:
        if x[0] == 'let': o += f'let {x[1]} = {n(x[2])}; '
        else:
            k = f'{{ return {n(x[2])}; }}'; o += f'if ({cn(x[1])}) ' + (f'{k} else {{ unit }}; ' if x[0] == 'ret' else f'{{ unit }} else {k}; ')
    return f'fn {m}({", ".join(a+": usize" for a in ps)}, c: bool, d: bool) -> {"E" if s else "usize"} {{ {o}{n(t)} }}\n'
def T(b):
    if not b: return 'unit'
    t, z = b[0], T(b[1:])
    if t[0] == 'guard': return f'if ({cn(t[1])}) {{\n    {z} }} else {{ unit }}'
    if t[0] == 'let': return f'let {t[1]} = {n(t[2])};\n    {z}'
    if t[0] == 'use': return f'see(read(element(t, {n(t[1])})));\n    {z}'
    return f'let {t[2]} = {t[3]}({", ".join(map(n, t[4]))}, c, d);\n    let {t[1]} = match {t[2]} {{ A({t[5]}) => {{ {t[5]} }}, K({t[6]}) => {{ {n(t[7])} }}, N => {{ usize(0) }}, }};\n    {z}'
def val(x, v, F):
    z = x[0]
    if z == 'c': return x[1]
    if z == 'v': return v[x[1]]
    if z == 'if': return val(x[2] if co(x[1], v, F) else x[3], v, F)
    if z == 'call': return run(F[x[1]], [val(a, v, F) for a in x[2]], v, F)
    if z in ('A', 'K', 'N'): return (z, *(val(a, v, F) for a in x[1:]))
    a, b = val(x[1], v, F), val(x[2], v, F)
    if z in '/%' and not b: raise Bad(x)
    r = {'-': lambda: a-b, '+': lambda: a+b, '/': lambda: a//b, '%': lambda: a%b}[z]()
    if not 0 <= r <= MAX: raise Bad(x)
    return r
def co(x, v, F):
    if x[0] == 'b': return v[x[1]]
    a, d = val(x[2], v, F), val(x[3], v, F); return {'<': a < d, '<=': a <= d, '>': a > d, '>=': a >= d, '!=': a != d, '==': a == d}[x[1]]
def run(f, args, v, F):
    w = dict(zip(f[1], args), c=v['c'], d=v['d'])
    for x in f[2]:
        if x[0] == 'let': w[x[1]] = val(x[2], w, F)
        elif co(x[1], w, F) == (x[0] == 'ret'): return val(x[2], w, F)
    return val(f[3], w, F)
def ev(b, v, F):
    for t in b:
        if t[0] == 'guard':
            if not co(t[1], v, F): return 0
        elif t[0] == 'let': v[t[1]] = val(t[2], v, F)
        elif t[0] == 'use':
            if val(t[1], v, F) >= SIZE: raise Bad(t)
        else:
            o = run(F[t[3]], [val(a, v, F) for a in t[4]], v, F)
            if o[0] == 'K': v[t[6]] = o[1]
            v[t[1]] = o[1] if o[0] == 'A' else val(t[7], v, F) if o[0] == 'K' else 0
    return 1
def check(comp, p):
    q = subprocess.run([comp, '--check', p], capture_output=True, text=True)
    return '' if q.returncode == 0 else (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or [0, 'CRASH '+str(q.returncode)])[1], q.stderr
def program(i):
    g = G(random.Random(SEED*1000003+i)); b = g.program()
    return 'sum E { A(usize), K(usize), N }\nfn see(x: u8) -> unit { unit }\n' + ''.join(map(helper, g.fns.values())) + \
        f'fn f(a: ref<read,Array<u8,{SIZE}>>, p: usize, q: usize, r: usize, c: bool, d: bool) -> unit {{\n    let t = array_span(a);\n    {T(b)}\n}}\nfn main() -> unit {{ unit }}\n', b, g.fns
def one(i):
    src, b, F = program(i)
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d, 'x.nl'); p.write_text(src); code, err = check(C, p); old = check(BASE, p)[0] if BASE else None
    wrong, rr, hit = None, random.Random(i), 0
    for _ in range(400):
        v = {x: rr.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, MAX]) for x in 'pqr'}; v['c'], v['d'] = rr.random() < .5, rr.random() < .5; s = dict(v)
        try: hit += ev(b, v, F)
        except Bad as e: wrong = (s, e.args[0]); break
    return src, code, wrong, err, old, hit
if __name__ == '__main__':
    t = collections.Counter(); out = pathlib.Path('call_out'); out.mkdir(exist_ok=True); new = lost = hit = 0
    with cf.ProcessPoolExecutor(3) as ex:
        for i, (src, code, wrong, err, old, h) in enumerate(ex.map(one, range(N), chunksize=20)):
            key = ('wrong' if wrong else 'fine', code or 'ACCEPT'); t[key] += 1
            hit += not code and h > 0; new += bool(old) and not code and h > 0; gone = bool(code) and old == '' and h > 0 and not wrong; lost += gone
            if key == ('wrong', 'ACCEPT') or gone or 'CRASH' in code or 'INTERNAL' in code or code[:2] in ('P5', 'P1', 'P3', 'P6') or t[key] < 3:
                (out/f'{"lost" if gone else key[0]}-{code or "ACCEPT"}-{i}.nl').write_text(src+f'// {wrong}\n// '+err.replace('\n', '\n// '))
    for k, v in sorted(t.items()): print(*k, v)
    print('accepted that reach a use', hit, '| of these newly accepted', new, '| lost', lost)

"""The span form of p2493/relations/armfuzz.py: the length is that of a span parameter,
and `last` is one less. LOOP=1 makes only loops that can leave before their body ends.
Random programs whose arms, loops, matches and helpers check and compute values of their own
before they join. A fact that holds only on one path must not reach the code after it.
Every accepted program is evaluated here, without the compiler, on many inputs.

python3 armfuzz.py COMPILER COUNT SEED [BASELINE]
"""
import collections, concurrent.futures as cf, pathlib, random, re, subprocess, sys, tempfile
C, N, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
BASE = sys.argv[4] if len(sys.argv) > 4 else None
MAX, SIZE = 2**64-1, 6
class Bad(Exception): pass
class Stop(Exception): pass
class Leave(Exception): pass
class Left(Exception): pass
RESULT = __import__("os").environ.get("LOOP")   # programs about a loop that can leave before its body ends
class G:
    def __init__(g, r): g.r = r; g.k = 0; g.fns = []
    def new(g, p): g.k += 1; return f'{p}{g.k}'
    def num(g, e): return ('c', g.r.choice([0, 1, 2, SIZE])) if g.r.random() < .2 else ('v', g.r.choice(e[-4:] if g.r.random() < .5 else e))
    def cond(g, e):
        r = g.r.random()
        if r < .35: return ('bv', g.r.choice('cd'))
        c = ('cmp', g.r.choice(['<', '<=', '<', '<=', '>', '>=', '==', '!=']), g.num(e), g.num(e))
        return (g.r.choice(['and', 'or']), c, g.check(e)) if r > .85 else c
    def check(g, e): return ('cmp', g.r.choice(['<', '<=']), g.num(e), g.num(e) if g.r.random() < .7 else ('c', SIZE))
    def value(g, e, depth, where):
        """Statements with a result, on a path of their own."""
        e = list(e); b = []
        for _ in range(g.r.choice([0, 1, 1, 2])):
            b += g.let(e, depth, where)
        return b, g.num(e) if g.r.random() < .8 else ('v', e[-1])
    def let(g, e, depth, where):
        """One binding that every use after it can name."""
        r, x, out = g.r.random(), g.new('n'), []
        if r < .10: out.append(('let', x, g.num(e)))
        elif r < .20:
            a, b = g.num(e), g.num(e)
            if g.r.random() < .9: out.append(('chk', g.new('k'), ('cmp', '<=', b, a), ('c', 0), where))
            out.append(('let', x, ('-', a, b)))
        elif r < .27:
            a, b = g.num(e), g.num(e); out += [('chk', g.new('k'), ('cmp', '<=', y, ('c', SIZE)), ('c', 0), where) for y in (a, b)]; out.append(('let', x, ('+', a, b)))
        elif r < .31:
            a, b = g.num(e), g.num(e); k = g.r.choice([('cmp', '!=', b, ('c', 0)), ('cmp', '<', ('c', 0), b)])
            q = (g.r.choice('/%%'), a, b)
            if g.r.random() < .5: out.append(('if', x, k, ([], q), ([], g.r.choice([('c', 0), a, b]))))
            else: out += [('chk', g.new('k'), k, ('c', 0), where), ('let', x, q)]
        elif r < .34: out.append(('let', x, (g.r.choice('/%'), g.num(e), ('c', g.r.choice([1, 2, 3])))))
        elif r < .50: out.append(('chk', x, g.check(e), g.num(e), where))
        elif r < .56: out.append(('assert', g.check(e))); out.append(('let', x, g.num(e)))
        elif depth and r < .78: out.append(('if', x, g.cond(e), g.value(e, depth-1, where), g.value(e, depth-1, where)))
        elif depth and r < .86:
            y = g.new('x'); out.append(('match', x, g.cond(e), g.num(e), y, g.value(e + [y], depth-1, where), g.value(e, depth-1, where)))
        elif depth and r < .94: i = g.new('i'); out.append(('loop', x, i, g.r.choice([0, 1, 2]), g.value(e, depth-1, 'break'), g.num(e)))
        elif depth and where == 'return unit':
            f = g.new('g'); ps = [g.new('a') for _ in range(3)]
            g.fns.append((f, ps, g.value(ps, depth-1, 'return'))); out.append(('call', x, f, [g.num(e) for _ in ps]))
        else: out.append(('let', x, g.num(e)))
        e.append(x); return out
    def early(g, e):
        """A loop that leaves on some paths before the values of its body are made."""
        x, i, inner, b, near = g.new('n'), g.new('i'), list(e), [], g.r.choice('pqr')
        for _ in range(g.r.choice([1, 1, 2])):
            if g.r.random() < .3: b += g.let(inner, 1, 'break')
            b.append(('left', g.cond(inner), g.num(inner)))
            k = ('c', g.r.choice([SIZE - 1, SIZE - 1, SIZE, SIZE + 1])); a = ('v', near if g.r.random() < .8 else g.r.choice(inner))
            b.append(('assert', ('cmp', '<=', a, k)))
            y, d = g.new('y'), ('-', k, a); q = g.r.random()
            if q < .6: b.append(('if', y, ('bv', g.r.choice('cd')), ([], d), ([], d if g.r.random() < .7 else g.num(inner))))
            else: z = g.new('z'); b += [('let', z, d), ('let', y, ('/', ('v', z), ('c', 2)))]
            inner.append(y)
        e.append(x); return [('early', x, i, g.r.choice([0, 1, 2]), (b, ('v', inner[-1]) if g.r.random() < .6 else g.num(inner)))], near, x
    def program(g):
        e = ['p', 'q', 'r']; b = []
        if g.r.random() < .7: b.append(('guard', ('cmp', '<=', ('v', 'q'), ('c', SIZE))))
        if RESULT:
            if g.r.random() < .3: b += g.let(e, 1, 'return unit')
            loop, near, x = g.early(e); b += loop
            if g.r.random() < .4: b.append(('assert', ('cmp', '<=', ('v', near), ('c', SIZE - 1))))
            b.append(('guard', ('cmp', g.r.choice(['<', '<=', '>']), ('v', x), g.num(e))))
            b.append(('use', ('v', near)) if g.r.random() < .7 else ('let', g.new('z'), ('-', ('c', SIZE - 1), ('v', near))))
            return b
        for _ in range(g.r.randint(1, 3)): b += g.let(e, 2, 'return unit')
        for _ in range(g.r.randint(1, 2)):
            if g.r.random() < .25: h = g.new('h'); b.append(('letb', h, g.cond(e), g.value(e, 1, 'return unit')[0], g.check(e), g.value(e, 1, 'return unit')[0], g.check(e))); b.append(('guard', ('bv', h)))
            elif g.r.random() < .8: b.append(('guard', g.check(e)))
            q = g.r.random(); a, d = g.num(e), g.num(e)
            if q < .5: b.append(('use', a))
            elif q < .7: b.append(('let', g.new('z'), ('-', a, d)))
            elif q < .85: b.append(('sub', g.new('s'), a, d))
            else: b.append(('use2', a, d))
        return b
def n(x): return 'len(t)' if x == ('c', SIZE) else 'last' if x == ('c', SIZE - 1) else f'usize({x[1]})' if x[0] == 'c' else x[1] if x[0] == 'v' else f'{n(x[1])} {x[0]} {n(x[2])}'
def cn(c): return c[1] if c[0] == 'bv' else f'{cn(c[1])} && {cn(c[2])}' if c[0] == 'and' else f'{cn(c[1])} || {cn(c[2])}' if c[0] == 'or' else f'{n(c[2])} {c[1]} {n(c[3])}'
def vb(v, w=''): return ' '.join(st(t) for t in v[0]) + (' ' if v[0] else '') + (f'break {n(v[1])};' if w else n(v[1]))
def st(t):
    z = t[0]
    if z == 'let': return f'let {t[1]} = {n(t[2])};'
    if z == 'assert': return f'assert({cn(t[1])});'
    if z == 'chk': return f'let {t[1]} = if ({cn(t[2])}) {{ {n(t[3])} }} else {{ {t[4]}{"" if t[4] == "return unit" else " usize(0)"}; }};'
    if z == 'if': return f'let {t[1]} = if ({cn(t[2])}) {{ {vb(t[3])} }} else {{ {vb(t[4])} }};'
    if z == 'match': return f'let o{t[1]} = if ({cn(t[2])}) {{ Option<usize>::Some({n(t[3])}) }} else {{ Option<usize>::None }}; let {t[1]} = match o{t[1]} {{ Some({t[4]}) => {{ {vb(t[5])} }}, None => {{ {vb(t[6])} }}, }};'
    if z == 'loop': return f'let {t[1]} = loop ({t[2]} = usize(0)) {{ if ({t[2]} < usize({t[3]})) {{ continue({t[2]} + usize(1)); }} else {{ {vb(t[4], 1)} }} }};'
    if z == 'left': return f'if ({cn(t[1])}) {{ break {n(t[2])}; }} else {{ unit }};'
    if z == 'early': return f'let {t[1]} = loop ({t[2]} = usize(0)) {{ {vb(t[4], 1)} }};'
    if z == 'call': return f'let {t[1]} = {t[2]}({", ".join(map(n, t[3]))}, c, d, len(t));'
    if z == 'letb': return f'let {t[1]} = if ({cn(t[2])}) {{ {" ".join(map(st, t[3]))} {cn(t[4])} }} else {{ {" ".join(map(st, t[5]))} {cn(t[6])} }};'
    if z == 'sub': return f'let {t[1]} = subspan(t, {n(t[2])}, {n(t[3])});'
    if z == 'use': return f'see(read(element(t, {n(t[1])})));'
    if z == 'use2': return f'see(read(element(t, {n(t[1])} + {n(t[2])})));'
def T(b, i):
    p, o = '    '*i, ''
    for k, t in enumerate(b):
        if t[0] == 'guard': return o + f'{p}if ({cn(t[1])}) {{\n{T(b[k+1:], i+1)}{p}}} else {{ unit }}\n'
        o += p + st(t).replace('; let ', f';\n{p}let ') + '\n'
    return o + p + 'unit\n'
def ev(b, v, fns, live):
    def m(x):
        if x[0] == 'c': return LEN[0] if x[1] == SIZE else LEN[0] - 1 if x[1] == SIZE - 1 else x[1]
        if x[0] == 'v': return v[x[1]]
        a, d = m(x[1]), m(x[2])
        if x[0] in '/%' and not d: raise Bad(x)
        r = {'-': lambda: a-d, '+': lambda: a+d, '/': lambda: a//d, '%': lambda: a%d}[x[0]]()
        if not 0 <= r <= MAX: raise Bad(x)
        return r
    def c(x):
        if x[0] == 'bv': return v[x[1]]
        if x[0] == 'and': return c(x[1]) and c(x[2])
        if x[0] == 'or': return c(x[1]) or c(x[2])
        a, d = m(x[2]), m(x[3]); return {'<': a < d, '<=': a <= d, '>': a > d, '>=': a >= d, '!=': a != d, '==': a == d}[x[1]]
    def val(s): ev(s[0], v, fns, live); return m(s[1])
    for t in b:
        z = t[0]
        if z == 'guard':
            if not c(t[1]): return
        elif z == 'let': v[t[1]] = m(t[2])
        elif z == 'assert':
            if not c(t[1]): raise Stop
        elif z == 'chk':
            if not c(t[2]): raise Leave
            v[t[1]] = m(t[3])
        elif z == 'if': v[t[1]] = val(t[3] if c(t[2]) else t[4])
        elif z == 'match':
            if c(t[2]): v[t[4]] = m(t[3]); v[t[1]] = val(t[5])
            else: v[t[1]] = val(t[6])
        elif z == 'loop':
            try: v[t[1]] = val(t[4])
            except Leave: v[t[1]] = 0
        elif z == 'left':
            if c(t[1]): raise Left(m(t[2]))
        elif z == 'early':
            try: v[t[1]] = val(t[4])
            except Left as left: v[t[1]] = left.args[0]
            except Leave: v[t[1]] = 0
        elif z == 'call':
            f, ps, body = fns[t[2]]; w = dict(zip(ps, map(m, t[3])), c=v['c'], d=v['d'])
            def go():
                ev(body[0], w, fns, live); return w[body[1][1]] if body[1][0] == 'v' else LEN[0] if body[1][1] == SIZE else body[1][1]
            try: v[t[1]] = go()
            except Leave: v[t[1]] = 0
        elif z == 'letb':
            i = 3 if c(t[2]) else 5; ev(t[i], v, fns, live); v[t[1]] = c(t[i+1])
        elif z == 'sub':
            if m(t[2]) + m(t[3]) > LEN[0]: raise Bad(t)
        elif z == 'use':
            live.add(id(t))
            if m(t[1]) >= LEN[0]: raise Bad(t)
        elif z == 'use2':
            live.add(id(t))
            if m(t[1]) + m(t[2]) >= LEN[0]: raise Bad(t)
LEN = [SIZE]
def check(comp, p):
    q = subprocess.run([comp, '--check', p], capture_output=True, text=True)
    return '' if q.returncode == 0 else (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or [0, 'CRASH '+str(q.returncode)])[1], q.stderr
def program(i):
    g = G(random.Random(SEED*1000003+i)); b = g.program()
    src = 'fn see(x: u8) -> unit { unit }\n' + ''.join(f'fn {f}({", ".join(a+": usize" for a in ps)}, c: bool, d: bool, len0: usize) -> usize {{ {vb(v).replace("len(t)", "len0")} }}\n' for f, ps, v in g.fns)
    return src + f'fn f(t: span<read,u8>, p: usize, q: usize, r: usize, c: bool, d: bool) -> unit {{\n    if (usize(0) < len(t)) {{\n    let last = len(t) - usize(1);\n{T(b, 1)}    }} else {{ unit }}\n}}\nfn main() -> unit {{ unit }}\n', b, {f: (f, ps, v) for f, ps, v in g.fns}
def one(i):
    src, b, fns = program(i)
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d, 'x.nl'); p.write_text(src); code, err = check(C, p); old = check(BASE, p)[0] if BASE else None
    wrong, rr, live = None, random.Random(i), set()
    for _ in range(300):
        LEN[0] = rr.choice([1, 2, 4, 5, 6, 7, 9])
        v = {x: rr.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, MAX]) for x in 'pqr'}; v['c'], v['d'] = rr.random() < .5, rr.random() < .5; s = dict(v)
        try: ev(b, v, fns, live)
        except Bad as e: wrong = (LEN[0], s, e.args[0]); break
        except (Stop, Leave): pass
    return src, code, wrong, err, old, len(live)
if __name__ == '__main__':
    t = collections.Counter(); out = pathlib.Path('/tmp/w/spanarm_out'); out.mkdir(exist_ok=True); new = lost = hit = 0
    with cf.ProcessPoolExecutor(4) as ex:
        for i, (src, code, wrong, err, old, h) in enumerate(ex.map(one, range(N), chunksize=20)):
            key = ('wrong' if wrong else 'fine', code or 'ACCEPT'); t[key] += 1
            gone = bool(code) and old == '' and not wrong
            hit += not code and h > 0; new += bool(old) and not code; lost += gone
            if key == ('wrong', 'ACCEPT') or 'CRASH' in code or 'INTERNAL' in code or code[:2] in ('P5', 'P1', 'P3', 'P6') or gone:
                (out/f'{"lost" if gone else key[0]}-{code or "ACCEPT"}-{i}.nl').write_text(src+f'// {wrong}\n// '+err.replace('\n', '\n// '))
    for k, v in sorted(t.items()): print(*k, v)
    print('accepted that reach a use', hit, '| newly accepted', new, '| lost', lost)

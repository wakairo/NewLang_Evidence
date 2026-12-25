"""Random functions about loops whose parameters stay related to lengths that only the caller knows.

Loops can be left early on some paths, count up and down, carry several numbers, and stand before, inside or after
checks. Fields of a local struct are read directly and written on some paths. Every accepted function is evaluated
here, without the compiler, on many inputs. `main` does not call it, so CHECK knows no number.

python3 loopfuzz.py COMPILER COUNT SEED [BASELINE]
"""
import collections, concurrent.futures as cf, os, pathlib, random, re, subprocess, sys, tempfile
C, N, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
BASE = sys.argv[4] if len(sys.argv) > 4 else None
MAX, FIELDS = 2**64-1, ('left', 'other')
NEAR = os.environ.get('NEAR')   # programs that are right in most places
class Bad(Exception): pass
class Stop(Exception): pass
class Out(Exception): pass
class Again(Exception): pass
class Ret(Exception): pass
class G:
    def __init__(g, r): g.r, g.k = r, 0
    def new(g, p): g.k += 1; return f'{p}{g.k}'
    def pick(g, e): return g.r.choice(e[-5:] if g.r.random() < .6 else e)
    def num(g, e): return ('c', g.r.choice([0, 0, 1, 1, 2, 3])) if g.r.random() < .15 else ('v', g.pick(e))
    def bound(g, e): return g.r.choice([('len', 's'), ('len', 's'), ('len', 't'), ('v', 'n'), ('v', 'z'), g.num(e)])
    def cond(g, e):
        a, b = g.num(e), g.bound(e); o = g.r.choice(['<', '<', '<', '<=', '>', '>=', '!=', '=='])
        if g.r.random() < .3: a, b, o = b, a, {'<': '>', '<=': '>=', '>': '<', '>=': '<='}.get(o, o)
        if g.r.random() < .15: return ('c?',)
        return ('cmp', o, a, b)
    def positive(g, a): return g.r.choice([('cmp', '<', ('c', 0), a), ('cmp', '>', a, ('c', 0)), ('cmp', '!=', a, ('c', 0)), ('cmp', '>=', a, ('c', 1))])
    def use(g, e, out):
        """A use whose check may have been made, or left out, or replaced by one that is nearly right."""
        r, x = g.r.random(), g.new('x')
        if r < .5:
            out.append(('let', x, ('el', g.r.choice('sst'), g.num(e))))
        elif r < .7:
            out.append(('let', x, ('-', g.bound(e), g.num(e))))
        elif r < .8:
            a, b = g.num(e), g.num(e); out.append(('let', x, ('sub', g.r.choice('sst'), a, b)))
        elif r < .9: out.append(('let', x, ('-', g.num(e), ('c', 1))))
        else: out.append(('let', x, ('+', g.num(e), ('c', 1))))
        e.append(x)
    def lets(g, e, out, n):
        for _ in range(n):
            r, x = g.r.random(), g.new('x')
            if r < .15: out.append(('let', x, ('len', g.r.choice('sst')))); e.append(x)
            elif r < .30: out.append(('let', x, ('f', g.r.choice(FIELDS)))); e.append(x)
            elif r < .40: out.append(('set', g.r.choice(FIELDS), g.num(e)))
            elif r < .47: out.append(('when', g.cond(e), [('set', g.r.choice(FIELDS), g.num(e))]))
            elif r < .55: out.append(('sel', x, g.cond(e), g.num(e), g.num(e))); e.append(x)
            elif r < .62: out.append(('early', g.cond(e)))
            else: g.use(e, out)
    def step(g, e, p, plan):
        r = g.r.random()
        if plan == 'up' and r < .85: return ('+', ('v', p), ('c', 1))
        if plan == 'down' and r < .85: return ('-', ('v', p), ('c', 1))
        if plan == 'keep' and r < .7: return ('v', p)
        return g.num(e) if r < .95 else ('+', g.num(e), ('c', 1))
    def near(g, e, ps, plans, depth):
        """The parameters are checked first and then used as their plan allows."""
        e = list(e); r = g.r; i = r.randrange(len(ps)); p, plan = ps[i], plans[i]; k = r.random()
        if k < .04: return g.exits(e, ps, plans, 1)
        wrong = r.random() < .06
        c = g.positive(('v', p)) if plan == 'down' else ('cmp', '<=' if wrong else '<', ('v', p), r.choice([('len', 's'), ('v', 'n'), ('v', r.choice(ps))]))
        body, x, y = [], g.new('x'), g.new('x')
        steps = []
        for q, how in zip(ps, plans):
            if how == 'up': steps.append(('+', ('v', q), ('c', 1)))
            elif how == 'down': steps.append(('-', ('v', q), ('c', 1)))
            elif how == 'keep' and r.random() < .8: steps.append(('v', q))
            else: steps.append(('v', r.choice(ps + ['n'])))
        if plan == 'down':
            body.append(('let', x, ('-', ('v', p), ('c', 1)))); e.append(x)
            steps = [('v', x) if q == p else s for q, s in zip(ps, steps)]
        for _ in range(r.choice([1, 1, 2])):
            z = g.new('x'); w = r.random(); a = ('v', r.choice(ps + e[-2:]))
            body.append(('let', z, ('el', 's', a) if w < .6 else ('-', r.choice([('len', 's'), ('v', 'n')]), a) if w < .85 else ('f', r.choice(FIELDS)))); e.append(z)
        if r.random() < .3: body.append(('set', r.choice(FIELDS), g.num(e)))
        if wrong and r.random() < .5: steps[r.randrange(len(ps))] = g.num(e)
        last = [('cont', steps)]
        if r.random() < .35: last = [('ifx', g.cond(e), last, [('brk', ('v', r.choice(ps)))])]
        if r.random() < .25 and depth: last = [('ifx', g.cond(e), last, [('cont', [('v', q) if h in ('keep', 'any') else s for q, h, s in zip(ps, plans, steps)])])]
        return [('ifx', c, body + last, [('brk', ('v', r.choice(ps)))])]
    def exits(g, e, ps, plans, depth):
        """Every path ends in a Continue, a Break or a Return."""
        if NEAR and depth == 3: return g.near(e, ps, plans, depth)
        e = list(e); out = []
        g.lets(e, out, g.r.choice([0, 0, 1, 1, 2]))
        r = g.r.random()
        if depth and r < .6:
            a, b = g.exits(e, ps, plans, depth-1), g.exits(e, ps, plans, depth-1)
            c = g.cond(e)
            for p, plan in zip(ps, plans):
                if plan == 'down' and g.r.random() < .5: c = g.positive(('v', p))
                if plan == 'up' and g.r.random() < .5: c = ('cmp', '<', ('v', p), g.bound(e))
            return out + [('ifx', c, a, b)]
        if r < .75: return out + [('cont', [g.step(e, p, q) for p, q in zip(ps, plans)])]
        return out + ([('brk', g.num(e[-len(ps)-4:]))] if r < .97 else [('ret',)])
    def loop(g, e, out):
        n = g.r.choice([1, 2, 2, 3]); ps, x = [g.new('p') for _ in range(n)], g.new('r')
        plans = [g.r.choice(['up', 'up', 'down', 'down', 'keep', 'any']) for _ in ps]
        inits = [('c', g.r.choice([0, 0, 1])) if q == 'up' and g.r.random() < .7 else g.bound(e) if q == 'down' else g.num(e) for q in plans]
        out.append(('loop', x, ps, inits, g.exits(e + ps, ps, plans, 3))); e.append(x)
    def program(g):
        e, out = ['n', 'z'], []
        g.lets(e, out, g.r.choice([0, 1])); 
        k = g.r.choice([1, 1, 2]); wraps = []
        for _ in range(k):
            if g.r.random() < .6: out.append(('early', g.r.choice([('cmp', '>', ('v', 'n'), ('len', 's')), ('cmp', '>=', ('v', 'n'), ('len', 's')), ('cmp', '==', ('len', 's'), ('c', 0)), ('cmp', '>', ('len', 's'), ('len', 't')), g.cond(e)])))
            place = g.r.random()
            if place < .45: g.loop(e, out)
            else:
                # the loop stands in an arm, in a match, in a loan or in a block
                f, a = list(e), []; g.loop(f, a); x = g.new('y'); kind = 'in' if place < .75 else g.r.choice(['match', 'loan', 'block'])
                q = ('v', a[-1][1])
                if g.r.random() < .2: a = [('in', g.new('y'), g.cond(e), a, q, None)]; q = ('v', a[0][1])
                other = None if kind != 'in' or g.r.random() < .3 else ('v', g.pick(e)) if g.r.random() < .3 else ('c', 0)
                out.append((kind, x, g.cond(e), a, q, other)); e.append(x)
            if g.r.random() < .5:
                # one arm checks what a use needs, and sometimes the same use stands after it
                k = ('v', e[-1]); m = g.r.choice(['len', 'el']); lim = g.r.choice(['s', 's', 't'])
                u = ('-', ('len', lim), k) if m == 'len' else ('el', lim, k)
                w = ('v', g.r.choice(['n', 'z', e[-1]])); x, y = g.new('x'), g.new('y')
                out.append(('arm', y, ('cmp', g.r.choice(['<', '<', '<=']), w, ('len', lim)), [('let', x, u)], ('v', x))); e.append(y)
                if g.r.random() < .4: z = g.new('x'); out.append(('let', z, u)); e.append(z)
            if g.r.random() < .5: out.append(('early', g.cond(e)))
            if g.r.random() < .35:
                f = list(e); a = []; g.use(f, a); x = g.new('y'); out.append(('arm', x, g.cond(e), a, ('v', f[-1]))); e.append(x)
            if g.r.random() < .6: g.use(e, out)
        return out
def n(x):
    k = x[0]
    if k == 'c': return f'usize({x[1]})'
    if k == 'v': return x[1]
    if k == 'len': return f'len({x[1]})'
    if k == 'el': return f'read(element({x[1]}, {n(x[2])}))'
    if k == 'sub': return f'len(subspan({x[1]}, {n(x[2])}, {n(x[3])}))'
    if k == 'f': return f'b@{x[1]}'
    return f'{n(x[1])} {k} {n(x[2])}'
def cn(c): return 'c' if c[0] == 'c?' else f'{n(c[2])} {c[1]} {n(c[3])}'
def st(t):
    k = t[0]
    if k == 'let': return f'let {t[1]} = {n(t[2])};'
    if k == 'set': return f'loan_write(b@{t[1]}) {{ |w| store(w, {n(t[2])}) }};'
    if k == 'when': return f'if ({cn(t[1])}) {{ {" ".join(map(st, t[2]))} unit }} else {{ unit }};'
    if k == 'sel': return f'let {t[1]} = if ({cn(t[2])}) {{ {n(t[3])} }} else {{ {n(t[4])} }};'
    if k == 'early': return f'if ({cn(t[1])}) {{ return usize(77); }} else {{ unit }};'
    if k == 'arm': return f'let {t[1]} = if ({cn(t[2])}) {{ {" ".join(map(st, t[3]))} {n(t[4])} }} else {{ usize(0) }};'
    if k == 'in': return f'let {t[1]} = if ({cn(t[2])}) {{ {" ".join(map(st, t[3]))} {n(t[4])} }} else {{ {n(t[5]) if t[5] else "return usize(76);"} }};'
    if k == 'match': return f'let o{t[1]} = Option<usize>::Some(n); let {t[1]} = match o{t[1]} {{ None => {{ usize(0) }}, Some(w{t[1]}) => {{ {" ".join(map(st, t[3]))} {n(t[4])} }}, }};'
    if k == 'loan': return f'let a{t[1]} = Array<u8,2>{{u8(1), u8(2)}}; let {t[1]} = loan_read(a{t[1]}) {{ |r| {" ".join(map(st, t[3]))} {n(t[4])} }};'
    if k == 'block': return f'let {t[1]} = {{ {" ".join(map(st, t[3]))} {n(t[4])} }};'
    if k == 'ifx': return f'if ({cn(t[1])}) {{ {" ".join(map(st, t[2]))} }} else {{ {" ".join(map(st, t[3]))} }}'
    if k == 'cont': return f'continue({", ".join(map(n, t[1]))});'
    if k == 'brk': return f'break {n(t[1])};'
    if k == 'ret': return 'return usize(78);'
    return f'let {t[1]} = loop ({", ".join(f"{p} = {n(i)}" for p, i in zip(t[2], t[3]))}) {{\n        ' + '\n        '.join(map(st, t[4])) + '\n    };'
def text(b): return ('struct Room { left: usize, other: usize }\nfn f(s: span<read,usize>, t: span<read,usize>, n: usize, z: usize, c: bool) -> usize {\n    let b = Room { left: n, other: z };\n    '
                     + '\n    '.join(map(st, b)) + '\n    usize(0)\n}\nfn main() -> unit { unit }\n')
def ev(b, v, live):
    def m(x):
        k = x[0]
        if k == 'c': return x[1]
        if k == 'v': return v[x[1]]
        if k == 'len': return len(v[x[1]])
        if k == 'f': return v['.'][x[1]]
        if k == 'el':
            i = m(x[2]); live.add(id(x))
            if i >= len(v[x[1]]): raise Bad(n(x), i, len(v[x[1]]))
            return v[x[1]][i]
        if k == 'sub':
            a, d = m(x[2]), m(x[3]); live.add(id(x))
            if a + d > len(v[x[1]]): raise Bad(n(x), a, d)
            return d
        a, d = m(x[1]), m(x[2]); live.add(id(x)); r = a-d if k == '-' else a+d
        if not 0 <= r <= MAX: raise Bad(n(x), a, d)
        return r
    def c(x):
        if x[0] == 'c?': return v['c']
        a, d = m(x[2]), m(x[3]); return {'<': a < d, '<=': a <= d, '>': a > d, '>=': a >= d, '!=': a != d, '==': a == d}[x[1]]
    for t in b:
        k = t[0]
        if k == 'let': v[t[1]] = m(t[2])
        elif k == 'set': v['.'][t[1]] = m(t[2])
        elif k == 'when':
            if c(t[1]): ev(t[2], v, live)
        elif k == 'sel': v[t[1]] = m(t[3] if c(t[2]) else t[4])
        elif k == 'early':
            if c(t[1]): raise Ret
        elif k == 'arm':
            if c(t[2]): ev(t[3], v, live); v[t[1]] = m(t[4])
            else: v[t[1]] = 0
        elif k == 'in':
            if c(t[2]): ev(t[3], v, live); v[t[1]] = m(t[4])
            elif t[5]: v[t[1]] = m(t[5])
            else: raise Ret
        elif k in ('match', 'loan', 'block'): ev(t[3], v, live); v[t[1]] = m(t[4])
        elif k == 'ifx': ev(t[2] if c(t[1]) else t[3], v, live)
        elif k == 'cont': raise Again([m(x) for x in t[1]])
        elif k == 'brk': raise Out(m(t[1]))
        elif k == 'ret': raise Ret
        else:
            now = [m(x) for x in t[3]]
            for _ in range(40):
                v.update(zip(t[2], now))
                try: ev(t[4], v, live)
                except Again as a: now = a.args[0]
                except Out as o: v[t[1]] = o.args[0]; break
            else: raise Stop
def check(comp, p, *o):
    try: q = subprocess.run([comp, *o, '--check', p], capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired: return 'SLOW', ''
    return '' if q.returncode == 0 else (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or [0, 'CRASH '+str(q.returncode)])[1], q.stderr
def one(i):
    b = G(random.Random(SEED*1000003+i)).program(); src = text(b)
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d, 'x.nl'); p.write_text(src); code, err = check(C, p); old = check(BASE, p)[0] if BASE else None
    emit = ''
    if not code:
        called = src.replace('fn main() -> unit { unit }', 'fn main() -> unit { let a = Array<usize,4>{usize(2), usize(9), usize(0), usize(3)}; let b = Array<usize,2>{usize(1), usize(3)};\n'
            '    let n = loan_read(a) { |x| let i = read(element(array_span(x), usize(3))); read(element(array_span(x), if (i < usize(4)) { i } else { usize(0) })) };\n'
            '    let r = loan_read(a) { |x| loan_read(b) { |y| f(array_span(x), array_span(y), n, n, true) } }; unit }')
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d, 'x.nl'); p.write_text(called)
            if not check(C, p)[0]:
                q = subprocess.run([C, p], capture_output=True, text=True, timeout=60); emit = 'EMITTED' if not q.returncode else 'NOT-EMITTED'
            else: emit = 'CALL-REFUSED'
    wrong, r, live, runs = None, random.Random(i), set(), 0
    for _ in range(400):
        s = [r.choice([0, 1, 2, 3, 4, 9, MAX]) for _ in range(r.choice([0, 0, 1, 2, 3, 4]))]; t = [r.choice([0, 1, 2, 3, 4, 9, MAX]) for _ in range(r.choice([0, 1, 2, 3, 4]))]
        v = {'s': s, 't': t, 'n': r.choice([0, 1, 2, 3, 4, 5, len(s), len(t), MAX]), 'z': r.choice([0, 1, 2, 3, 4, len(s), MAX]), 'c': r.random() < .5}
        v['.'] = {'left': v['n'], 'other': v['z']}; given = {k: v[k] for k in 'stnzc'}
        try: ev(b, v, live); runs += 1
        except Bad as e: wrong = (given, e.args); break
        except (Stop, Ret, RecursionError): pass
    return src, code, wrong, err, old, len(live), emit
if __name__ == '__main__':
    t = collections.Counter(); out = pathlib.Path(os.environ.get('OUT', 'out')); out.mkdir(exist_ok=True); new = lost = 0; first = None
    with cf.ProcessPoolExecutor(4) as ex:
        for i, (src, code, wrong, err, old, h, emit) in enumerate(ex.map(one, range(N), chunksize=20)):
            key = ('wrong' if wrong else 'fine', code or 'ACCEPT'); t[key] += 1
            gone = bool(code) and old == ''; new += bool(old) and not code; lost += gone
            if emit: t[('accepted', emit)] += 1
            if emit == 'NOT-EMITTED': (out/f'emit-{i}.nl').write_text(src)
            if key == ('wrong', 'ACCEPT') and first is None: first = i
            if key == ('wrong', 'ACCEPT') or 'CRASH' in code or 'INTERNAL' in code or code == 'SLOW' or not code.endswith(('BOUNDS', 'PRECISION', '')) or code[:2] in ('P5', 'P1', 'P3') or gone:
                (out/f'{"lost" if gone else key[0]}-{code or "ACCEPT"}-{i}.nl').write_text(src+f'// {wrong}\n// '+err.replace('\n', '\n// '))
    for k, v in sorted(t.items()): print(*k, v)
    print(f'seed {SEED} count {N} | newly accepted {new} | lost {lost} | first false accept {first}')

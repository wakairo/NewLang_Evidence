"""Random programs over checked sums, differences, open subspans, rewritten locals,
branches, matches, helpers and loops. An accepted program is evaluated here, without
the compiler, on many inputs; any wrong step is a false acceptance.

python3 rangefuzz.py COMPILER COUNT SEED
"""
import collections, concurrent.futures as cf, pathlib, random, re, subprocess, sys, tempfile
C, N, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
MAX = 2**64-1; SIZE = 6
class Bad(Exception): pass
class Stop(Exception): pass
class G:
    def __init__(s, r): s.r = r; s.k = 0; s.uses = 0
    def new(s, p): s.k += 1; return f'{p}{s.k}'
    def num(s, env):
        r = s.r.random()
        return ('c', s.r.choice([0, 1, 2, 3, SIZE-1, SIZE, SIZE+1])) if r < .22 or not env['n'] else ('v', s.r.choice(env['n'][-7:] if s.r.random() < .7 else env['n']))
    def cond(s, env):
        r = s.r.random()
        if env['b'] and r < .2: return ('bv', s.r.choice(env['b']))
        a, b = s.num(env), s.num(env)
        if s.r.random() < .5: b = ('c', s.r.choice([SIZE, SIZE-1, 3]))
        elif env['s'] and s.r.random() < .4: b = ('len', s.r.choice(env['s']))
        c = ('cmp', s.r.choice(['<', '<=', '<', '<=', '>', '>=', '!=', '==']), a, b)
        return c
    def block(s, env, depth, n):
        env = {k: list(v) for k, v in env.items()}; out = []
        for _ in range(n):
            r = s.r.random()
            if r < .16:
                x = s.new('n'); a, b = s.num(env), s.num(env); op = s.r.choice('+--')
                if s.r.random() < .75: out.append(('if', ('cmp', '<=', b, a if op == '-' else ('c', 3)), None, [('ret',)])) ; 
                if op == '+' and s.r.random() < .7: out.append(('if', ('cmp', '<=', a, ('c', SIZE)), None, [('ret',)]))
                out.append(('let', x, (op, a, b))); env['n'].append(x)
            elif r < .24: x = s.new('n'); out.append(('let', x, s.num(env))); env['n'].append(x)
            elif r < .32 and env['m']: x = s.new('n'); out.append(('let', x, ('v', s.r.choice(env['m'])))); env['n'].append(x)
            elif r < .40 and env['m']: out.append(('set', s.r.choice(env['m']), s.num(env)))
            elif r < .46:
                x = s.new('b'); q = s.r.random(); c = s.cond(env)
                if q < .4: c = (s.r.choice(['and', 'or']), c, s.cond(env)) if c[0] == 'cmp' else c
                elif q < .7: c = ('join', c, s.r.random() < .8)
                out.append(('letb', x, c)); env['b'].append(x)
            elif r < .54: out.append(('assert', s.cond(env)))
            elif r < .60: x = s.new('n'); a, b = s.num(env), s.num(env); out.append(('pick', x, s.cond(env), a, b)); env['n'].append(x)
            elif r < .68:
                x = s.new('s'); o = s.r.choice(env['s']); a, b = s.num(env), s.num(env)
                if s.r.random() < .8:
                    out.append(('if', ('cmp', '<=', a, ('len', o)), None, [('ret',)])); d = s.new('n')
                    out.append(('let', d, ('-l', o, a))); env['n'].append(d)
                    if s.r.random() < .6: out.append(('if', ('cmp', '<=', b, ('v', d)), None, [('ret',)]))
                    else: b = ('v', d)
                out.append(('sub', x, o, a, b)); env['s'].append(x)
            elif r < .84:
                o = s.r.choice(env['s']); a = s.num(env); s.uses += 1
                if s.r.random() < .55: out.append(('if', ('cmp', '<', a, ('len', o) if s.r.random() < .8 else ('c', SIZE)), [('use', o, a)], []))
                else: out.append(('use', o, a))
            elif depth and r < .92: out.append(('if', s.cond(env), s.block(env, depth-1, s.r.randint(1, 3)), s.block(env, depth-1, s.r.randint(0, 2))))
            elif depth:
                i, l = s.new('i'), s.new('l'); e2 = {k: list(v) for k, v in env.items()}; e2['n'] += [i, l]
                body = s.block(e2, depth-1, s.r.randint(1, 4)); out.append(('loop', i, l, s.num(env), s.r.choice([2, 3, 4]), body, s.num(e2)))
        return out
def E(e): return {'c': lambda: f'usize({e[1]})', 'v': lambda: e[1], 'len': lambda: f'len({e[1]})'}[e[0]]()
def Cn(c):
    if c[0] == 'bv': return c[1]
    if c[0] == 'cmp': return f'{E(c[2])} {c[1]} {E(c[3])}'
    if c[0] in ('and', 'or'):
        q = lambda x: Cn(x)
        return f"{q(c[1])} {'&&' if c[0]=='and' else '||'} {q(c[2])}"
    return f"if ({Cn(c[1])}) {{ {'true' if c[2] else 'false'} }} else {{ {'false' if c[2] else 'true'} }}"
def T(b, i, end):
    """Emit a statement list; an early return is nested so that every path yields end."""
    out, p = [], '    '*i
    for k, t in enumerate(b):
        z = t[0]
        if z == 'if' and t[2] is None:
            return ''.join(out) + f'{p}if ({Cn(t[1])}) {{\n{T(b[k+1:], i+1, end)}{p}}} else {{ {end} }}\n'
        if z == 'let':
            e = t[2]; x = E(e) if e[0] in 'cv' else f'len({e[1]}) - {E(e[2])}' if e[0] == '-l' else f'{E(e[1])} {e[0]} {E(e[2])}'
            out.append(f'{p}let {t[1]} = {x};\n')
        elif z == 'letb': out.append(f'{p}let {t[1]} = {Cn(t[2])};\n')
        elif z == 'set': out.append(f'{p}loan_write({t[1]}) {{ |c| store(c, {E(t[2])}) }};\n')
        elif z == 'assert': out.append(f'{p}assert({Cn(t[1])});\n')
        elif z == 'pick': out.append(f'{p}let {t[1]} = if ({Cn(t[2])}) {{ {E(t[3])} }} else {{ {E(t[4])} }};\n')
        elif z == 'sub': out.append(f'{p}let {t[1]} = subspan({t[2]}, {E(t[3])}, {E(t[4])});\n')
        elif z == 'use': out.append(f'{p}see(read(element({t[1]}, {E(t[2])})));\n')
        elif z == 'if': out.append(f'{p}if ({Cn(t[1])}) {{\n{T(t[2], i+1, "unit")}{p}}} else {{\n{T(t[3], i+1, "unit")}{p}}};\n')
        elif z == 'loop':
            _, a, l, st, n, body, nx = t
            out.append(f'{p}let u{a} = loop ({a} = usize(0), {l} = {E(st)}) {{\n{p}    if ({a} < usize({n})) {{\n{T(body, i+2, "unit")[:-1] if False else B(body, i+2, a, nx)}{p}    }} else {{ break unit; }}\n{p}}};\n')
    return ''.join(out) + f'{p}{end}\n'
def B(body, i, a, nx):
    # an early return inside a loop body becomes break
    return T(body, i, 'break unit;').rsplit('break unit;', 1)[0].rstrip(' ') + '    '*i + f'continue({a} + usize(1), {E(nx)});\n' if not any(t[0]=='if' and t[2] is None for t in body) else BR(body, i, a, nx)
def BR(body, i, a, nx):
    for k, t in enumerate(body):
        if t[0] == 'if' and t[2] is None:
            head = T(body[:k], i, ''); p = '    '*i
            return head.rstrip()+'\n' + f'{p}if ({Cn(t[1])}) {{\n{BR(body[k+1:], i+1, a, nx)}{p}}} else {{ break unit; }}\n'
    return T(body, i, '').rstrip() + '\n' + '    '*i + f'continue({a} + usize(1), {E(nx)});\n'
def ev(b, v):
    def n(e): return e[1] if e[0] == 'c' else v[e[1]] if e[0] == 'v' else v[e[1]][1]
    def c(x):
        if x[0] == 'bv': return v[x[1]]
        if x[0] == 'and': return c(x[1]) and c(x[2])
        if x[0] == 'or': return c(x[1]) or c(x[2])
        if x[0] == 'join': return c(x[1]) == x[2]
        a, d = n(x[2]), n(x[3]); return {'<': a < d, '<=': a <= d, '>': a > d, '>=': a >= d, '!=': a != d, '==': a == d}[x[1]]
    for t in b:
        z = t[0]
        if z == 'if' and t[2] is None:
            if not c(t[1]): return 'ret'
        elif z == 'let':
            e = t[2]
            if e[0] in 'cv': r = n(e)
            elif e[0] == '-l': r = v[e[1]][1] - n(e[2])
            else: r = n(e[1]) + n(e[2]) if e[0] == '+' else n(e[1]) - n(e[2])
            if not 0 <= r <= MAX: raise Bad(t)
            v[t[1]] = r
        elif z == 'letb': v[t[1]] = c(t[2])
        elif z == 'set': v[t[1]] = n(t[2])
        elif z == 'assert':
            if not c(t[1]): raise Stop
        elif z == 'pick': v[t[1]] = n(t[3]) if c(t[2]) else n(t[4])
        elif z == 'sub':
            a, d = n(t[3]), n(t[4]); o = v[t[2]]
            if a + d > o[1]: raise Bad(t)
            v[t[1]] = (o[0]+a, d)
        elif z == 'use':
            if n(t[2]) >= v[t[1]][1]: raise Bad(t)
            HIT[0] += 1
        elif z == 'if': ev(t[2] if c(t[1]) else t[3], v)
        elif z == 'loop':
            _, a, l, st, m, body, nx = t; i, x = 0, n(st)
            while i < m:
                v[a], v[l] = i, x
                if ev(body, v) == 'ret': break
                i, x = i+1, n(nx)
HIT = [0]
PS = ['p', 'q', 'r', 'w']
def fix(b):
    """An early return is only well placed at the top or in a loop body."""
    out = []
    for t in b:
        if t[0] == 'if' and t[2] is not None: t = ('if', t[1], flat(fix(t[2])), flat(fix(t[3])))
        elif t[0] == 'loop': t = (*t[:5], fix(t[5]), t[6])
        out.append(t)
    return out
def flat(b):
    for k, t in enumerate(b):
        if t[0] == 'if' and t[2] is None: return b[:k] + [('if', t[1], flat(b[k+1:]), [])]
    return b
def one(i):
    r = random.Random(SEED*1000003+i); g = G(r)
    m = ['m1', 'm2']; b = fix(g.block({'n': PS[:], 'b': [], 'm': m, 's': ['t']}, 2, r.randint(3, 9)))
    init = [r.choice([0, 2, 3, 5]), r.choice(PS)]
    src = 'fn see(x: u8) -> unit { unit }\nfn f(a: ref<read,Array<u8,%d>>, %s) -> unit {\n    let t = array_span(a);\n    let m1 = usize(%d);\n    let m2 = %s;\n%s}\nfn main() -> unit { unit }\n' % (SIZE, ', '.join(p+': usize' for p in PS), init[0], init[1], T(b, 1, 'unit'))
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d, 'x.nl'); p.write_text(src)
        q = subprocess.run([C, '--check', p], capture_output=True, text=True)
    wrong = None; rr = random.Random(i); vals = [0, 1, 2, 3, 4, 5, 6, 7, 8, MAX-1, MAX]
    HITS = 0
    for _ in range(300):
        v = {x: rr.choice(vals if rr.random() < .3 else vals[:7]) for x in PS}; start = dict(v)
        v['t'] = (0, SIZE); v['m1'] = init[0]; v['m2'] = v[init[1]]
        try: ev(b, v)
        except Bad as e: wrong = (start, e.args[0]); break
        except Stop: pass
    code = '' if q.returncode == 0 else (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or [0, 'CRASH '+str(q.returncode)])[1]
    return src, code, wrong, q.stderr, sum(bool(x[0] == 'use' or x[0] == 'if' and x[2] and any(y[0] == 'use' for y in x[2])) for x in b)
if __name__ == '__main__':
    t = collections.Counter(); out = pathlib.Path('rf_out'); out.mkdir(exist_ok=True); uses = 0
    with cf.ProcessPoolExecutor(2) as ex:
        for i, (src, code, wrong, err, u) in enumerate(ex.map(one, range(N), chunksize=20)):
            k = ('wrong' if wrong else 'fine', code or 'ACCEPT'); t[k] += 1
            if k[1] == 'ACCEPT': uses += u
            if k == ('wrong', 'ACCEPT') or 'CRASH' in code or 'INTERNAL' in code or (k[0] == 'fine' and code and t[k] <= 6) or 'P5' in code:
                (out/f'{k[0]}-{k[1]}-{i}.nl').write_text(src+f'// {wrong}\n// '+err.replace('\n', '\n// '))
    for k, v in sorted(t.items()): print(*k, v)
    print('uses in accepted programs', uses)

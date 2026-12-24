"""Random nested loops. Every accepted program is evaluated without the
compiler, and must not overflow, divide by zero or leave an array.
nestfuzz.py COMPILER COUNT SEED [NATIVE_EVERY]"""
import collections, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

class Bad(Exception): pass
class Slow(Exception): pass
class Ret(Exception):
    def __init__(s, v): s.v = v
class Brk(Exception):
    def __init__(s, v): s.v = v
class Cont(Exception):
    def __init__(s, v): s.v = v

VALUES = (0, 1, 2, 3, 5, 7, 8, 9, 200, 255)

class Gen:
    def __init__(s, r): s.r = r; s.k = 0; s.loops = 0; s.deep = 0
    def name(s, p): s.k += 1; return f"{p}{s.k}"
    def atom(s, env):
        r = s.r
        if r.random() < .25: return ('lit', r.choice((0, 1, 2, 3, 7, 8, 9)))
        return ('var', r.choice(env[-6:] if r.random() < .6 else env))
    def cond(s, env):
        a = ('var', s.r.choice(env[-6:]))
        return ('cmp', s.r.choice(('<', '<=', '>', '>=', '==')), a, s.atom(env))
    def expr(s, env):
        r = s.r.random()
        if r < .35: return s.atom(env)
        return ('op', s.r.choice('++--*/%'), s.atom(env), s.atom(env))
    def true_of(s, e, env):
        """A condition that makes the operation defined, or nearly so."""
        _, op, a, b = e; x = s.r.random()
        if op == '-': return ('cmp', '<=' if x < .85 else '>=', b, a)
        if op in '/%': return ('cmp', '>' if x < .85 else '>=', b, ('lit', 0))
        lim = s.r.choice((7, 8, 9, 15, 100))
        return ('cmp', '<=' if x < .85 else '>=', a if s.r.random() < .5 else b, ('lit', lim))
    def stmts(s, env, muts, loop, depth, n):
        out = []; env = list(env)
        for _ in range(n):
            x = s.r.random()
            if x < .22:
                e = s.expr(env); v = s.name('x')
                if e[0] == 'op' and s.r.random() < .8:
                    guards = [s.true_of(e, env)]
                    if e[1] in '+*': 
                        guards = [('cmp', '<=', e[2], ('lit', s.r.choice((7, 9, 15)))), ('cmp', '<=', e[3], ('lit', s.r.choice((8, 9, 16))))]
                        if s.r.random() < .12: guards.pop(s.r.randrange(2))
                    for g in guards: out.append(('exitif', ('not', g), s.leave(env, loop)))
                out.append(('let', v, e)); env.append(v)
            elif x < .42 and muts:
                out.append(('set', s.r.choice(muts), s.expr(env) if s.r.random() < .3 else s.atom(env)))
            elif x < .60:
                i = s.atom(env)
                body = ('store', i, s.atom(env)) if s.r.random() < .5 else ('load', s.name('x'), i)
                c = ('cmp', '<', i, ('lit', 8) if s.r.random() < .85 else s.atom(env))
                if i[0] == 'lit' or s.r.random() < .25: out.append(body); 
                elif body[0] == 'load':
                    out.append(('exitif', ('not', c), s.leave(env, loop))); out.append(body)
                else: out.append(('if', c, [body], []))
                if body[0] == 'load' and out[-1] is body: env.append(body[1])
            elif x < .75:
                a, _ = s.stmts(env, muts, loop, depth, s.r.randrange(1, 3)); b, _ = s.stmts(env, muts, loop, depth, s.r.randrange(0, 2))
                if s.r.random() < .15 and loop: a = a + [s.leave(env, loop)]
                out.append(('if', s.cond(env), a, b))
            elif depth < 3 and s.loops < 5:
                v = s.name('g'); out.append(('letloop', v, s.loop(env, muts, depth + 1))); env.append(v)
        return out, env
    def leave(s, env, loop):
        x = s.r.random()
        if loop and x < .45: return ('break', s.atom(env))
        return ('return', s.atom(env))
    def loop(s, env, muts, depth):
        r = s.r; s.loops += 1; s.deep = max(s.deep, depth)
        i = s.name('i'); extra = [s.name('p') for _ in range(r.randrange(0, 3))]
        up = r.random() < .8
        init = [('lit', 0) if r.random() < .7 else s.atom(env)] if up else [s.atom(env)]
        inits = init + [s.atom(env) for _ in extra]
        env2 = env + [i] + extra
        bound = s.atom(env) if r.random() < .7 else ('lit', r.choice((2, 3, 7, 8)))
        body, env3 = s.stmts(env2, muts, True, depth, r.randrange(1, 4))
        if up: test = ('cmp', '<' if r.random() < .93 else '<=', ('var', i), bound); step = ('op', '+', ('var', i), ('lit', 1))
        else: test = ('cmp', '>', ('var', i), ('lit', 0)); step = ('op', '-', ('var', i), ('lit', 1))
        args = [step] + [r.choice((('var', p), ('var', p), s.atom(env3))) for p in extra]
        if r.random() < .5:   # the counter's test around the body
            return (i, extra, inits, [('ifend', test, body + [('continue', args)], [('break', s.atom(env2))])])
        return (i, extra, inits, [('exitif', ('not', test), s.leave(env2, True))] + body + [('continue', args)])

# ---- source text
def t_atom(a): return f"u8({a[1]})" if a[0] == 'lit' else a[1]
def t_expr(e): return f"{t_atom(e[2])} {e[1]} {t_atom(e[3])}" if e[0] == 'op' else t_atom(e)
NEG = {'<': '>=', '<=': '>', '>': '<=', '>=': '<', '==': '!='}
def t_cond(c):
    if c[0] == 'not':
        _, op, a, b = c[1]; return f"{t_atom(a)} {NEG[op]} {t_atom(b)}"
    return f"{t_atom(c[2])} {c[1]} {t_atom(c[3])}"
def t_stmt(s, d):
    p = '    ' * d; k = s[0]
    if k == 'let': return f"{p}let {s[1]} = {t_expr(s[2])};\n"
    if k == 'set':
        return f"{p}let w{id(s)} = {t_expr(s[2])};\n{p}loan_write({s[1]}) {{ |z| store(z, w{id(s)}) }};\n"
    if k == 'store': return f"{p}store(element(array_span(arr), usize({t_atom(s[1])})), {t_atom(s[2])});\n"
    if k == 'load': return f"{p}let {s[1]} = read(element(array_span(arr), usize({t_atom(s[2])})));\n"
    if k == 'exitif': return f"{p}if ({t_cond(s[1])}) {{ {t_stmt(s[2], 0).strip()} }} else {{ unit }};\n"
    if k == 'if':
        return f"{p}if ({t_cond(s[1])}) {{\n{t_body(s[2], d+1)}{p}}} else {{\n{t_body(s[3], d+1)}{p}}};\n"
    if k == 'ifend':
        return f"{p}if ({t_cond(s[1])}) {{\n{t_all(s[2], d+1)}{p}}} else {{\n{t_all(s[3], d+1)}{p}}}\n"
    if k == 'letloop': return f"{p}let {s[1]} = {t_loop(s[2], d)};\n"
    if k == 'return': return f"{p}return {t_atom(s[1])};\n"
    if k == 'break': return f"{p}break {t_atom(s[1])};\n"
    if k == 'continue': return f"{p}continue({', '.join(t_expr(a) for a in s[1])});\n"
def t_all(b, d): return ''.join(t_stmt(s, d) for s in b)
def t_body(b, d):
    end = b and b[-1][0] in ('return', 'break', 'continue')
    return t_all(b, d) + ('' if end else '    ' * d + 'unit\n')
def t_loop(l, d):
    i, extra, inits, body = l
    ps = ', '.join(f"{n} = {t_atom(a)}" for n, a in zip([i] + extra, inits))
    return f"loop ({ps}) {{\n{t_all(body, d+1)}{'    '*d}}}"

# ---- evaluation without the compiler
class Eval:
    def __init__(s, env, arr): s.env = env; s.arr = arr; s.steps = 0
    def atom(s, a): return a[1] if a[0] == 'lit' else s.env[a[1]]
    def expr(s, e):
        if e[0] != 'op': return s.atom(e)
        a, b = s.atom(e[2]), s.atom(e[3]); op = e[1]
        if op in '/%' and b == 0: raise Bad('zero')
        v = {'+': a + b, '-': a - b, '*': a * b, '/': a // b if b else 0, '%': a % b if b else 0}[op]
        if not 0 <= v <= 255: raise Bad('range')
        return v
    def cond(s, c):
        if c[0] == 'not': return not s.cond(c[1])
        a, b = s.atom(c[2]), s.atom(c[3])
        return {'<': a < b, '<=': a <= b, '>': a > b, '>=': a >= b, '==': a == b}[c[1]]
    def idx(s, a):
        v = s.atom(a)
        if v >= 8: raise Bad('index')
        return v
    def run(s, body):
        for x in body:
            s.steps += 1
            if s.steps > 30000: raise Slow
            k = x[0]
            if k in ('let', 'set'): s.env[x[1]] = s.expr(x[2])
            elif k == 'store': s.arr[s.idx(x[1])] = s.atom(x[2])
            elif k == 'load': s.env[x[1]] = s.arr[s.idx(x[2])]
            elif k == 'exitif':
                if s.cond(x[1]): s.run([x[2]])
            elif k in ('if', 'ifend'): s.run(x[2] if s.cond(x[1]) else x[3])
            elif k == 'return': raise Ret(s.atom(x[1]))
            elif k == 'break': raise Brk(s.atom(x[1]))
            elif k == 'continue': raise Cont([s.expr(a) for a in x[1]])
            elif k == 'letloop':
                i, extra, inits, b = x[2]; vals = [s.atom(a) for a in inits]
                while True:
                    s.env.update(zip([i] + extra, vals))
                    try: s.run(b)
                    except Cont as c: vals = c.v; continue
                    except Brk as c: s.env[x[1]] = c.v; break
                    assert False

def program(seed):
    r = random.Random(seed)
    while True:
        g = Gen(r); env = ['n', 'm', 'q', 't', 'u']; muts = ['t', 'u']
        head = []
        for v in ('n', 'm'):
            if r.random() < .6: head.append(('exitif', ('not', ('cmp', '<=', ('var', v), ('lit', r.choice((3, 7, 8, 9))))), ('return', ('lit', 0))))
        body, env = g.stmts(env, muts, False, 0, r.randrange(3, 6))
        if g.deep >= 2: break
    body = head + body + [('return', g.atom(env))]
    src = ("fn f(arr: ref<write,Array<u8,8>>, n: u8, m: u8, q: u8) -> u8 {\n    let t = q;\n    let u = m;\n"
           + t_all(body, 1) + "}\n")
    names = {}
    import re
    src = re.sub(r'\bw\d{6,}\b', lambda m: names.setdefault(m[0], f"w{len(names)}"), src)
    return body, src

def evaluate(body, n, m, q):
    arr = [1, 2, 3, 4, 5, 6, 7, 0]
    e = Eval(dict(n=n, m=m, q=q, t=q, u=m), arr)
    try: e.run(body)
    except Ret as x: return x.v, arr
    assert False

def inputs(seed):
    r = random.Random(seed ^ 0x55)
    return [(r.choice(VALUES), r.choice(VALUES), r.choice(VALUES)) for _ in range(30)]

def one(seed):
    body, src = program(seed)
    d = tempfile.mkdtemp(dir=TMP); p = f"{d}/a.nl"
    native = EVERY and seed % EVERY == 0
    good, bad = [], None
    for x in inputs(seed):
        try: good.append((x, *evaluate(body, *x)))
        except Bad as e: bad = bad or (x, str(e))
        except Slow: pass
    main = "fn main() -> unit {\n"
    for (n, m, q), v, arr in good[:4]:
        k = len(main)
        main += (f"    let a{k} = Array<u8,8>{{{', '.join(f'u8({c})' for c in (1,2,3,4,5,6,7,0))}}};\n"
                 f"    let v{k} = loan_write(a{k}) {{ |z| f(z, u8({n}), u8({m}), u8({q})) }};\n    assert(v{k} == u8({v}));\n")
        for j, c in enumerate(arr):
            main += f"    let e{k}_{j} = loan_read(a{k}) {{ |z| read(element(array_span(z), usize({j}))) }};\n    assert(e{k}_{j} == u8({c}));\n"
    open(p, 'w').write(src + "\nfn main() -> unit { unit }\n")
    try: r = subprocess.run([CC, '--check', p], capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired: return seed, 'timeout', '', bad
    why = r.stderr.split(': ', 1)[-1][:60].replace('\n', ' ') if r.returncode else ''
    code = r.returncode
    res = 'ok' if code == 0 else 'refused' if 0 < code < 5 else f'crash{code}'
    if 'INTERNAL' in r.stderr or 'P14-LOOP-NESTED' in r.stderr or 'RESOURCE' in r.stderr: res = 'odd'
    if res == 'ok' and bad: res = 'UNSAFE'
    if res == 'ok' and native and good:
        open(p, 'w').write(src + "\n" + main + "    unit\n}\n")
        r = subprocess.run([CC, p], capture_output=True, text=True, timeout=300)
        if r.returncode: res, why = 'noc', r.stderr[:150]
        else:
            open(f"{d}/a.c", 'w').write(r.stdout)
            g = subprocess.run(['gcc-14', '-std=c17', '-O1', '-w', '-fsanitize=address,undefined', f"{d}/a.c", '-o', f"{d}/a"], capture_output=True, text=True)
            if g.returncode: res, why = 'gcc', g.stderr[:200]
            else:
                x = subprocess.run([f"{d}/a"], capture_output=True, text=True, timeout=60)
                res = 'native' if x.returncode == 0 else 'WRONG'
                why = x.stderr[:150] if x.returncode else ''
    if res not in ('ok', 'native', 'refused'):
        open(f"{OUT}/{res}-{seed}.nl", 'w').write(open(p).read())
    subprocess.run(['rm', '-rf', d])
    return seed, res, why, bad

if __name__ == '__main__':
    CC, n, s0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); EVERY = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    TMP = tempfile.mkdtemp(); OUT = '/home/user/w/nest/out'; os.makedirs(OUT, exist_ok=True)
    c = collections.Counter(); w = collections.Counter(); safe = collections.Counter()
    with ThreadPoolExecutor(4) as ex:
        for seed, res, why, bad in ex.map(one, range(s0, s0 + n)):
            c[res] += 1; safe[(bool(bad), 'accepted' if res in ('ok', 'native', 'UNSAFE', 'WRONG') else 'other')] += 1
            if why: w[(res, why)] += 1
            if res not in ('ok', 'native', 'refused'): print(seed, res, why, bad, flush=True)
    print(dict(c)); print({f"{'bad' if k[0] else 'fine'}-{k[1]}": v for k, v in safe.items()})
    for k, v in w.most_common(18): print(v, *k)

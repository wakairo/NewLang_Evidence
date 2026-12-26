"""python3 gapfuzz.py SEED COUNT NEWLANGC...: functions that pass as definitions, and are then called.

Every generated body keeps its accesses inside the span, so no call may be refused. An interpreter gives the
elements after each call, and the accepted programs are run against it (ASan and UBSan every tenth time).
Prints each code that refuses a call of an accepted definition, and every wrong value as !!!."""
import collections, os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
seed, count = int(sys.argv[1]), int(sys.argv[2])
KINDS = ('u16', 'byte', 'Pair')

def lit(t, v):
    return {'u16': f'u16({v})', 'byte': f'byte(u8({v}))', 'Pair': f'Pair {{ a: u16({v}), b: u8({v % 7}) }}'}[t]

class Gen:
    def __init__(s, r): s.r, s.n, s.t = r, 0, r.choice(KINDS)
    def name(s): s.n += 1; return f'x{s.n}'
    def block(s, depth, known, loop):
        out = [s.stmt(depth, known, loop) for _ in range(s.r.choice((1, 1, 2, 2, 3)))]
        return ('block', out)
    def stmt(s, depth, known, loop):
        r = s.r; k = r.random()
        if known and (k < .55 or depth == 0):
            i, j = r.choice(known), r.choice(known)
            return r.choice((('swap', i, j), ('swap', i, j), ('store', i, r.randrange(200)), ('move', i, j, s.name()),
                             ('replace', i, j, s.name()), ('step', i, s.name())))
        if depth == 0: return ('nop',)
        if k < .65: return ('flag', s.block(depth - 1, known, loop), s.block(depth - 1, known, loop))
        if k < .85 or loop:
            i = r.choice(('usize(0)', 'usize(1)', 'usize(2)', 'k'))
            return ('has', i, s.block(depth - 1, known + [i], loop), s.block(depth - 1, known, loop))
        i = s.name()
        if r.random() < .3:
            j = s.name()
            return ('ends', i, j, s.name(), s.block(depth - 1, known + [i, j], True))
        return ('loop', i, s.block(depth - 1, known + [i], True))

def text(t, s):
    k = s[0]; e = lambda i: f'element(s, {i})'
    if k == 'block': return ' '.join(text(t, x) for x in s[1]) + ' unit'
    if k == 'nop': return 'unit;'
    if k == 'swap': return f'swap({e(s[1])}, {e(s[2])});'
    if k == 'store': return f'store({e(s[1])}, {lit(t, s[2])});'
    if k == 'move': return f'let {s[3]} = read({e(s[1])}); store({e(s[2])}, {s[3]});'
    if k == 'replace': return f'let {s[3]} = replace({e(s[1])}, {lit(t, 5)}); store({e(s[2])}, {s[3]});'
    if k == 'step':
        x = s[2]
        if t == 'byte': return f'let {x} = u8(read({e(s[1])})); if ({x} < u8(255)) {{ store({e(s[1])}, byte({x} + u8(1))) }} else {{ unit }};'
        if t == 'u16': return f'let {x} = read({e(s[1])}); if ({x} < u16(300)) {{ store({e(s[1])}, {x} + u16(1)) }} else {{ unit }};'
        return f'let {x} = read({e(s[1])}); store({e(s[1])}, Pair {{ a: {x}@a, b: u8(3) }});'
    if k == 'flag': return f'if (f) {{ {text(t, s[1])} }} else {{ {text(t, s[2])} }};'
    if k == 'has': return f'if ({s[1]} < n) {{ {text(t, s[2])} }} else {{ {text(t, s[3])} }};'
    if k == 'loop': return f'loop ({s[1]} = usize(0)) {{ if ({s[1]} < n) {{ {text(t, s[2])}; continue({s[1]} + usize(1)); }} else {{ break unit; }} }};'
    if k == 'ends': return (f'loop ({s[1]} = usize(0), {s[3]} = n) {{ if ({s[1]} < {s[3]}) {{ let {s[2]} = {s[3]} - usize(1); '
                            f'if ({s[1]} < {s[2]}) {{ {text(t, s[4])}; continue({s[1]} + usize(1), {s[2]}); }} else {{ break unit; }} }} else {{ break unit; }} }};')

def go(t, s, a, env):
    k = s[0]; at = lambda i: int(i[6:-1]) if i.startswith('usize') else env[i]
    if k == 'block':
        for x in s[1]: go(t, x, a, env)
    elif k == 'swap': i, j = at(s[1]), at(s[2]); a[i], a[j] = a[j], a[i]
    elif k == 'store': a[at(s[1])] = val(t, s[2])
    elif k == 'move': a[at(s[2])] = a[at(s[1])]
    elif k == 'replace': o = a[at(s[1])]; a[at(s[1])] = val(t, 5); a[at(s[2])] = o
    elif k == 'step':
        i = at(s[1])
        a[i] = (a[i][0], 3) if t == 'Pair' else a[i] + (a[i] < (255 if t == 'byte' else 300))
    elif k == 'flag': go(t, s[1] if env['f'] else s[2], a, env)
    elif k == 'has': go(t, s[2] if at(s[1]) < len(a) else s[3], a, env)
    elif k == 'loop':
        for i in range(len(a)): go(t, s[2], a, {**env, s[1]: i})
    elif k == 'ends':
        i, h = 0, len(a)
        while i < h - 1: go(t, s[4], a, {**env, s[1]: i, s[2]: h - 1}); i, h = i + 1, h - 1

def val(t, v): return (v, v % 7) if t == 'Pair' else v
def run(*c): return subprocess.run(c, capture_output=True, text=True, timeout=60)
def code(q): return '' if not q.returncode else (re.search(r'\[([\w-]+)\]', q.stderr) or [0, q.stderr[-80:]])[1]

def one(i):
    r = random.Random(seed * 1000003 + i); g = Gen(r); t = g.t
    body = g.block(3, [], False)
    head = ('struct Pair { a: u16, b: u8 }\n' if t == 'Pair' else '') + f'fn f(s: span<write,{t}>, f: bool, k: usize) -> unit {{ let n = len(s);\n{text(t, body)} }}\n'
    out = []
    with tempfile.TemporaryDirectory() as d:
        p = d + '/x.nl'
        def check(K, main, *o): open(p, 'w').write(head + main); return run(K, *o, p)
        for K in sys.argv[3:]:
            q = check(K, '', '--check') if K != sys.argv[3] or len(sys.argv) == 4 else check(K, 'fn main() -> unit { unit }\n', '--check')
            if q.returncode: out.append((K, 'definition ' + code(q))); continue
            for n in range(4):
                flag, k = r.random() < .5, r.randrange(4)
                a = [r.randrange(250) for _ in range(n)]; b = [val(t, v) for v in a]
                go(t, body, b, {'f': flag, 'k': k})
                same = lambda x, v: f'assert({x}@a == u16({v[0]})); assert({x}@b == u8({v[1]}));' if t == 'Pair' else f'let y{x} = u8({x}); assert(y{x} == u8({v}));' if t == 'byte' else f'assert({x} == u16({v}));'
                main = (f'fn main() -> unit {{ let a = Array<{t},{n}>{{{", ".join(lit(t, v) for v in a)}}}; loan_write(a) {{ |p| f(array_span(p), {str(flag).lower()}, usize({k})) }};\n'
                        + ' '.join(f'let v{x} = loan_read(a) {{ |p| read(element(array_span(p), usize({x}))) }}; {same("v%d" % x, v)}' for x, v in enumerate(b)) + ' unit }\n')
                q = check(K, main)
                if q.returncode: out.append((K, f'call {code(q)}')); os.environ.get('SHOW') == code(q) and print(head + main); continue
                open(d + '/x.c', 'w').write(q.stdout)
                c = run('gcc-14', '-std=c17', '-O2', '-Wall', '-Wextra', '-Werror', *(['-fsanitize=address,undefined'] if i % 10 == 0 else []), d + '/x.c', '-o', d + '/x')
                e = c if c.returncode else run(d + '/x')
                out.append((K, 'call ok'))
                if e.returncode: out.append((K, '!!! wrong')); print('!!!', K, i, n, e.stderr[-300:], head + main)
    return out

if __name__ == '__main__':
    with ThreadPoolExecutor(4) as x: C = collections.Counter(o for l in x.map(one, range(count)) for o in l)
    for k, v in sorted(C.items()): print(v, *k)

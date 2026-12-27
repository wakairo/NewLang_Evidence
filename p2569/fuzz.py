#!/usr/bin/env python3
"""fuzz.py COMPILER FROM TO [--run]: random programs that read a field again after other writes (#2569).

A read that found a nonzero value guards a later division by the same field. The model runs every accepted
program on all small inputs: a division by zero there is UNSOUND. --run also runs every tenth accepted program."""
import collections, itertools, os, random, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
P = 'struct Q { x: usize, y: usize }\nstruct P { a: usize, b: usize, q: Q }\n'
LEAF = [('a',), ('b',), ('q', 'x'), ('q', 'y')]
class Zero(Exception): pass
class Ret(Exception): pass
class Brk(Exception): pass
class Gen:
    def __init__(g, seed):
        g.r = random.Random(seed); g.n = 0; g.made = {}
        g.div = 'wdiv' if seed % 5 == 3 else 'div'; g.kind = g.r.choice(('span', 'span', 'array', 'two', 'refs'))
        g.leave = seed % 3 == 1; g.returns = g.leave; g.even = seed % 2
        g.helpers = [g.helper(k) for k in range(g.r.choice((0, 1, 1, 2)))]
        refs = ['e%d' % i for i in range(3)] if g.kind != 'refs' else ['e0', 'e1']
        g.index = [g.r.choice((('i', 'j', '1') if g.kind != 'two' else ('i', 'j', 'i'))) for _ in refs]
        g.alias = g.r.random() < .5 # some caller passes what can be one element, or one span
        g.returns = g.leave and g.kind != 'array'; g.loops = 0; g.div = 'wdiv' if seed % 5 == 3 else 'div' # through a read of the whole element
        g.body = g.block({'refs': refs, 'vals': [], 'seen': [], 'depth': 0}, g.r.randint(3, 6))
        if seed % 9 == 1: # short: what a call wrote on its ways out, then a division by it
            g.body = []
            for _ in range(g.r.randint(1, 2)):
                h = g.r.randrange(len(g.helpers)) if g.helpers else None; f = getattr(g, 'often', LEAF[0]) if g.r.random() < .7 else g.r.choice(LEAF); at = g.r.choice(refs)
                if h is not None: g.body.append(('call', h, [at] + [g.r.choice(refs) for _ in g.helpers[h][0][1:]], ('n',)))
                g.body.append((g.div, at, f))
    def new(g, p='v'): g.n += 1; return '%s%d' % (p, g.n)
    def helper(g, k):
        g.loops = 1
        refs = ['p', 'o'][:g.r.choice((1, 1, 2))]
        kind = g.r.random()
        if kind < .35:
            f = g.r.choice(LEAF); b = [('back', 'p', f, ('n',))]
        elif kind < .7 and g.leave: # each way out writes, often the same field
            g.helpers = []; f, h = g.r.choice(LEAF), g.r.choice(LEAF); ways = []; g.often = f
            for _ in range(2):
                way = [('store', 'p', g.r.choice((f, f, h)), ('c', int(g.r.random() < (.75 if g.even else .5)))) for _ in range(g.r.randint(1, 2))]
                if g.r.random() < .4: way.insert(g.r.randint(0, len(way)), ('back', 'p', h, ('c', 1)))
                ways.append(way)
            v = g.new(); b = [('read', v, 'p', g.r.choice(LEAF)), ('ret', v, ways[0], g.r.random() < .5)] + ways[1]
        else:
            g.helpers = g.made.get('h', [])
            b = g.block({'refs': refs, 'vals': [], 'seen': [], 'depth': 1}, g.r.randint(1, 3))
        g.made.setdefault('h', []).append((refs, b)); return refs, b
    def val(g, e):
        x = g.r.random()
        if x < .3: return ('c', 0)
        if x < .45: return ('c', 1)
        if x < .6 or not e['vals']: return ('n',)
        return ('v', g.r.choice(e['vals']))
    def block(g, e, size):
        r = g.r; out = []; e = dict(e, vals=list(e['vals']), seen=list(e['seen']))
        for _ in range(size):
            x = r.random(); ref = r.choice(e['refs']); f = r.choice(LEAF)
            if x < .3 and e['depth'] < 3 or not e['seen'] and x < .6 and e['depth'] < 3:
                v = g.new(); s = r.random(); whole = r.random() < .2
                out.append(('whole' if whole else 'read', v, ref, f)); d = dict(e, depth=e['depth'] + 1, vals=e['vals'] + [v], seen=e['seen'] + [(ref, f)])
                e['vals'].append(v)
                out.append(('if', v, g.block(d, r.randint(1, 4)), g.block(dict(e, depth=e['depth'] + 1), r.randint(0, 1))))
            elif e.get('loop') and e['vals'] and x < .45:
                out.append(('brk', r.choice(e['vals']), g.block(dict(e, depth=3), r.randint(0, 2)), r.random() < .5))
            elif g.returns and e['vals'] and x < .4:
                v = r.choice(e['vals']); b = g.block(dict(e, depth=3), r.randint(0, 2)); out.append(('ret', v, b, r.random() < .5))
            elif x < .5:
                if e['seen'] and r.random() < .5: f = r.choice([z for z in LEAF if z != e['seen'][-1][1]])
                out.append(('store', ref, f, g.val(e)))
            elif x < .58: out.append(('back', ref, f, g.val(e)))
            elif x < .62: out.append(('all', ref, g.val(e)))
            elif x < .66: v = g.new(); out.append(('replace', v, ref, f, g.val(e))); e['vals'].append(v)
            elif x < .70: out.append(('copyq', ref, r.choice(e['refs'])))
            elif x < .82 and g.helpers:
                h = r.randrange(len(g.helpers)); out.append(('call', h, [r.choice(e['refs']) for _ in g.helpers[h][0]], g.val(e)))
                if g.leave and r.random() < .5: out.append((g.div, out[-1][2][0], r.choice(LEAF)))
            elif x < .87 and not g.loops and e['depth'] < 3:
                g.loops += 1; out.append(('loop', g.new('k'), g.block(dict(e, depth=e['depth'] + 1, loop=g.leave), r.randint(1, 3)))); g.loops -= 1
            elif e['seen']:
                out.append((g.div,) + (e['seen'][-1] if r.random() < .8 else r.choice(e['seen'])))
        return out
    # ---- text
    def path(g, ref, f, out, ind):
        if len(f) == 1: return '%s@%s' % (ref, f[0])
        m = g.new('m'); out.append(ind + 'let %s = %s@q;' % (m, ref)); return '%s@%s' % (m, f[1])
    def v(g, x): return {'c': lambda: 'usize(%d)' % x[1], 'n': lambda: 'n', 'v': lambda: x[1]}[x[0]]()
    def text(g, b, ind=' '):
        out = []
        for s in b:
            k = s[0]
            if k == 'read': out.append(ind + 'let %s = read(%s);' % (s[1], g.path(s[2], s[3], out, ind)))
            elif k == 'whole':
                w = g.new('w'); out.append(ind + 'let %s = read(%s);' % (w, s[2]))
                if len(s[3]) == 2: z = g.new('w'); out.append(ind + 'let %s = %s@q;' % (z, w)); w = z
                out.append(ind + 'let %s = %s@%s;' % (s[1], w, s[3][-1]))
            elif k == 'if': out += [ind + 'if (%s != usize(0)) {' % s[1], g.text(s[2], ind + ' '), ind + ' unit } else {', g.text(s[3], ind + ' '), ind + ' unit };']
            elif k in ('ret', 'brk'):
                a, b = [ind + ' unit'], [g.text(s[2], ind + ' '), ind + (' return unit;' if k == 'ret' else ' break unit;')]
                if s[3]: a, b = b, a
                out += [ind + 'if (%s != usize(0)) {' % s[1], *a, ind + ' } else {', *b, ind + ' };']
            elif k == 'store': out.append(ind + 'store(%s, %s);' % (g.path(s[1], s[2], out, ind), g.v(s[3])))
            elif k == 'replace': out.append(ind + 'let %s = replace(%s, %s);' % (s[1], g.path(s[2], s[3], out, ind), g.v(s[4])))
            elif k == 'back':
                w, a, b_, q, x, y = [g.new('w') for _ in range(6)]
                n = {f: z for f, z in zip(LEAF, (a, b_, x, y))}; n[s[2]] = g.v(s[3])
                out += [ind + 'let %s = read(%s);' % (w, s[1]), ind + 'let P { a: %s, b: %s, q: %s } = %s;' % (a, b_, q, w), ind + 'let Q { x: %s, y: %s } = %s;' % (x, y, q),
                        ind + 'store(%s, P { a: %s, b: %s, q: Q { x: %s, y: %s } });' % (s[1], n['a',], n['b',], n['q', 'x'], n['q', 'y'])]
            elif k == 'all': out.append(ind + 'store(%s, P { a: %s, b: usize(1), q: Q { x: usize(1), y: %s } });' % (s[1], g.v(s[2]), g.v(s[2])))
            elif k == 'copyq': w = g.new('w'); z = g.new('m'); y = g.new('m'); out += [ind + 'let %s = %s@q;' % (y, s[2]), ind + 'let %s = read(%s);' % (w, y), ind + 'store(%s@q, %s);' % (s[1], w)]
            elif k == 'call': out.append(ind + 'h%d(%s);' % (s[1], ', '.join(s[2] + [g.v(s[3])])))
            elif k == 'loop': out += [ind + 'loop (%s = usize(0)) {' % s[1], ind + ' if (%s < n) {' % s[1], g.text(s[2], ind + '  '), ind + '  continue(%s + usize(1)); } else { break unit; } };' % s[1]]
            elif k == 'wdiv':
                w = g.new('w'); out.append(ind + 'let %s = read(%s);' % (w, s[1]))
                if len(s[2]) == 2: z = g.new('w'); out.append(ind + 'let %s = %s@q;' % (z, w)); w = z
                d = g.new('d'); out += [ind + 'let %s = %s@%s;' % (d, w, s[2][-1]), ind + 'let %s = usize(20) / %s;' % (g.new('d'), d)]
            elif k == 'div': d = g.new('d'); out += [ind + 'let %s = read(%s);' % (d, g.path(s[1], s[2], out, ind)), ind + 'let %s = usize(20) / %s;' % (g.new('d'), d)]
        return '\n'.join(x for x in out if x)
    def source(g, main=''):
        g.n = 1000; s = P
        for k, (refs, b) in enumerate(g.helpers): s += 'fn h%d(%s, n: usize) -> unit {\n%s\n unit }\n' % (k, ', '.join('%s: ref<write,P>' % x for x in refs), g.text(b))
        if g.kind == 'refs': s += 'fn f(e0: ref<write,P>, e1: ref<write,P>, n: usize) -> unit {\n%s\n unit }\n' % g.text(g.body)
        else:
            heads = {'span': ('t: span<write,P>', ' ', ''), 'two': ('t: span<write,P>, u: span<write,P>', ' ', ''),
                     'array': ('c: P, d: P', ' let z = Array<P,2>{c, d}; loan_write(z) { |w| let t = array_span(w);', ' }')}[g.kind]
            e = ''.join(' let e%d = element(%s, %s);\n' % (k, 'u' if g.kind == 'two' and k == 2 else 't', 'usize(1)' if x == '1' else x) for k, x in enumerate(g.index))
            c = 'if (i < len(t)) { if (j < len(t)) { if (usize(1) < len(t)) { ' + ('if (i < len(u)) { if (j < len(u)) {' if g.kind == 'two' else '')
            s += 'fn f(%s, i: usize, j: usize, n: usize) -> unit {%s %s\n%s%s\n unit %s }%s }\n' % (heads[0], heads[1], c, e, g.text(g.body), ('} else { unit } } else { unit } ' if g.kind == 'two' else '') + '} else { unit } } else { unit } } else { unit', heads[2])
        if g.alias and g.kind == 'refs': s += 'fn top(t: span<write,P>, i: usize, j: usize, n: usize) -> unit { if (i < len(t)) { if (j < len(t)) { let p = element(t, i); let o = element(t, j); f(p, o, n) } else { unit } } else { unit } }\n'
        if g.alias and g.kind == 'two': s += 'fn top(t: span<write,P>, i: usize, j: usize, n: usize) -> unit { f(t, t, i, j, n) }\n'
        return s + 'fn main() -> unit {%s unit }\n' % main
    # ---- model
    def top(g, *a):
        try: g.run(*a)
        except Ret: pass
    def run(g, mem, env, b, st):
        for s in b:
            k = s[0]; val = lambda x: x[1] if x[0] == 'c' else st['n'] if x[0] == 'n' else st[x[1]]
            if k in ('read', 'whole'): st[s[1]] = mem[env[s[2]]][s[3]]
            elif k == 'if': g.run(mem, env, s[2] if st[s[1]] else s[3], dict(st))
            elif k == 'ret':
                if (st[s[1]] != 0) == s[3]: g.run(mem, env, s[2], dict(st)); raise Ret
            elif k == 'brk':
                if (st[s[1]] != 0) == s[3]: g.run(mem, env, s[2], dict(st)); raise Brk
            elif k == 'store' or k == 'back': mem[env[s[1]]][s[2]] = val(s[3])
            elif k == 'replace': o = mem[env[s[2]]][s[3]]; mem[env[s[2]]][s[3]] = val(s[4]); st[s[1]] = o
            elif k == 'all': x = val(s[2]); mem[env[s[1]]].update({LEAF[0]: x, LEAF[1]: 1, LEAF[2]: 1, LEAF[3]: x})
            elif k == 'copyq':
                for f in LEAF[2:]: mem[env[s[1]]][f] = mem[env[s[2]]][f]
            elif k == 'call': h = g.helpers[s[1]]; g.top(mem, dict(zip(h[0], [env[x] for x in s[2]])), h[1], {'n': val(s[3])})
            elif k == 'loop':
                try:
                    for _ in range(st['n']): g.run(mem, env, s[2], dict(st))
                except Brk: pass
            elif k[-3:] == 'div' and not mem[env[s[1]]][s[2]]: raise Zero
    def inputs(g, r):
        for i, j, n in itertools.product((0, 1), (0, 1), (0, 1, 2)):
            for _ in range(6):
                for same in ((0, 1) if g.kind == 'two' and g.alias else (0,)):
                    if g.kind != 'refs' or g.alias or i != j: yield i, j, n, same, [{f: r.choice((0, 1, 1, 2)) for f in LEAF} for _ in range(4)]
    def env(g, i, j, same):
        if g.kind == 'refs': return {'e0': i, 'e1': j}
        return {'e%d' % k: {'i': i, 'j': j, '1': 1}[x] + (2 if g.kind == 'two' and k == 2 and not same else 0) for k, x in enumerate(g.index)}
def one(a):
    exe, seed, run = a; g = Gen(seed); r = random.Random(seed ^ 0x5bd1); src = g.source(); divs = src.count('usize(20) /')
    if not divs: return 'no division', seed, None
    zero = None
    for i, j, n, same, mem in g.inputs(r):
        m = [dict(x) for x in mem]
        try: g.top(m, g.env(i, j, same), g.body, {'n': n})
        except Zero: zero = (i, j, n, same, mem); break
    p = tempfile.mktemp('.nl', dir='/dev/shm'); open(p, 'w').write(src)
    try:
        q = subprocess.run([exe, '--check', p], capture_output=True, text=True)
        if q.returncode:
            why = q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else 'exit %d %s' % (q.returncode, q.stderr[:80])
            return ('refused, model finds zero: ' if zero else 'refused, model safe: ') + why, seed, src if 'DIV' not in why else None
        if zero: return 'UNSOUND', seed, src + '// %r' % (zero,)
        c = subprocess.run([exe, p], capture_output=True, text=True)
        if c.returncode: return 'NO C', seed, src + c.stderr[:300]
        if run and seed % 10 == 0 and g.kind in ('array', 'refs'):
            calls = ''; k = 0; items = random.Random(seed).sample(list(g.inputs(r)), 5)
            for i, j, n, same, mem in items:
                m = [dict(x) for x in mem[:2]]; lit = lambda x: 'P { a: usize(%d), b: usize(%d), q: Q { x: usize(%d), y: usize(%d) } }' % tuple(x[f] for f in LEAF)
                if g.kind == 'array': calls += ' f(%s, %s, usize(%d), usize(%d), usize(%d));\n' % (lit(mem[0]), lit(mem[1]), i, j, n); continue
                if i == j: continue
                g.top(m, g.env(i, j, same), g.body, {'n': n}); k += 1
                calls += ' let c%d = %s; let d%d = %s;\n loan_write(c%d) { |w| loan_write(d%d) { |z| f(%s, usize(%d)) } };\n' % (k, lit(mem[0]), k, lit(mem[1]), k, k, 'w, z' if i == 0 else 'z, w', n)
                for v, x in (('c', m[0]), ('d', m[1])):
                    w = '%s%d' % (v, k); calls += ' let q%s = %s@q;\n' % (w, w)
                    for f in LEAF:
                        t = f[-1] + w; calls += ' let %s = %s@%s; assert(%s == usize(%d));\n' % (t, ('q' if len(f) == 2 else '') + w, f[-1], t, x[f])
            open(p, 'w').write(g.source(calls)); c = subprocess.run([exe, p], capture_output=True, text=True)
            if c.returncode: return 'main refused ' + (c.stderr.split('[')[1].split(']')[0] if '[' in c.stderr else c.stderr[:60]), seed, open(p).read()+c.stderr
            open(p + '.c', 'w').write(c.stdout)
            z = subprocess.run(['gcc-14', '-std=c17', '-O2', p + '.c', '-o', p + '.x'], capture_output=True, text=True)
            ok = not z.returncode and not subprocess.run([p + '.x']).returncode
            for t in ('.c', '.x'): os.path.exists(p + t) and os.remove(p + t)
            return ('ran' if ok else 'WRONG RUN'), seed, None if ok else open(p).read()
        return 'accepted', seed, None
    finally: os.remove(p)
if __name__ == '__main__':
    exe, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); C = collections.Counter(); shown = collections.Counter()
    with ProcessPoolExecutor(4) as ex:
        for k, seed, src in ex.map(one, [(exe, s, '--run' in sys.argv) for s in range(a, b)], chunksize=16):
            C[k] += 1
            if src and shown[k] < 1: shown[k] += 1; print('#####', k, seed); print(src)
    for k, v in sorted(C.items(), key=lambda x: -x[1]): print(v, k)

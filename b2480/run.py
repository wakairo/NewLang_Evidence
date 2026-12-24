"""Independent executor (finds UB by scanning the real heap) and C17 output for mini.py."""
import itertools, os, subprocess, tempfile
class UB(Exception): pass
class Trap(Exception): pass
class Limit(Exception): pass
class Node:
    def __init__(s, T, d, f): s.T, s.d, s.f, s.alive, s.refs = T, d, f, True, 0
class Cell:                                       # a grant, or half of one
    def __init__(s, k, r): s.k, s.r, s.used = k, r, False
class Dom:
    def __init__(s): s.live = 0; s.done = False

class Run:
    """unchecked=True drops the two run-time checks, as an `unchecked` promise would."""
    def __init__(s, prog, inputs=(), fail=(), unchecked=False, limit=4000):
        s.structs, s.fns = prog; s.inp = list(inputs); s.fail = set(fail); s.n = 0
        s.unchecked = unchecked; s.out = []; s.heap = []; s.limit = limit; s.steps = 0
        s.stat = dict(alloc=0, freed=0, take=0, refused=0); s.grants = []
    def main(s):
        s.call('main', [])
        if s.stat['alloc'] != s.stat['freed']: raise UB('backing leaked')
        return s.out
    def live(s, p):
        if not isinstance(p, Node): raise UB('null or non-pointer access')
        if not p.alive: raise UB('use after end')
        return p
    def links(s, n): return [n.f[f] for f, t in s.structs[n.T] if t and n.f[f] is not None]
    def audit(s):                                 # CLOSED(D) and the counts, from scratch
        c = {}
        for n in s.heap:
            for m in s.links(n):
                if not m.alive: raise UB('closure: link to ended node')
                if m.d is not n.d: raise UB('closure: link crosses domains')
                c[id(m)] = c.get(id(m), 0) + 1
        for n in s.heap:
            if c.get(id(n), 0) != n.refs: raise UB('count wrong')
    def e(s, x, env):
        k = x[0]
        if k == 'int': return x[1]
        if k == 'input': return s.inp.pop(0) if s.inp else 0
        if k == 'none': return None
        if k == 'some': return s.e(x[1], env)
        if k == 'var': return env[x[1]]
        if k == 'field': return s.live(env[x[1]]), x[2]
        if k == 'load': n, f = env[x[1]]; return s.live(n).f[f]
        if k == 'get': return s.live(env[x[1]]).f[x[2]]
        if k == 'same':
            a, b = s.e(x[1], env), s.e(x[2], env)
            for p in (a, b):
                if isinstance(p, Node): s.live(p)
            return a is b or (isinstance(a, tuple) and a == b)
        a, b = s.e(x[2], env), s.e(x[3], env)
        return {'+': lambda: (a+b) & 0xffffffff, '-': lambda: (a-b) & 0xffffffff,
                '==': lambda: a == b, '!=': lambda: a != b, '<': lambda: a < b}[x[1]]()
    def use(s, c, k):
        if not isinstance(c, Cell) or c.k != k or c.used: raise UB('authority reused')
        c.used = True; return c.r
    def grant(s, r): return Cell('grant', r)
    def ref(s, p, by):
        if p is not None: p.refs += by
    def block(s, b, env):
        env = dict(env)
        for x in b:
            r = s.stmt(x, env)
            if r: return r
    def stmt(s, x, env):
        s.steps += 1
        if s.steps > s.limit: raise Limit
        k = x[0]
        if k in ('yield', 'break', 'continue', 'return'): return k, [s.e(e, env) for e in x[1]]
        if k == 'domain': env[x[1]] = Dom()
        elif k == 'finalize':
            d = env[x[1]]
            if d.done: raise UB('domain finalized twice')
            if d.live: raise UB('leak') if s.unchecked else Trap('leak')
            d.done = True
        elif k == 'free': s.use(env[x[1]], 'grant'); s.stat['freed'] += 1
        elif k == 'split':
            r = s.use(env[x[1]], 'grant'); env[x[2]] = Cell('acell', r); env[x[3]] = Cell('scell', r)
        elif k == 'join':
            a, b = s.use(env[x[1]], 'acell'), s.use(env[x[2]], 'scell')
            if a is not b: raise UB('allocation of another backing')
            env[x[3]] = s.grant(a)
        elif k == 'out': s.out.append(s.e(x[1], env))
        elif k == 'set':
            p = s.live(env[x[1]]); v = s.e(x[3], env)
            if dict(s.structs[p.T])[x[2]]: s.ref(v, 1); s.ref(p.f[x[2]], -1)
            p.f[x[2]] = v; s.audit()
        else:
            r = s.rhs(x[2], env)
            if r[0] in ('break', 'continue', 'return'): return r
            env.update(zip(x[1], r[1]))
    def sub(s, b, env):
        r = s.block(b, env)
        return ('yield', []) if r is None else r
    def rhs(s, r, env):
        k = r[0]
        if k == 'expr':
            v = s.e(r[1], env)
            if isinstance(v, Cell): u = Cell(v.k, s.use(v, v.k)); v = u
            return 'yield', [v]
        if k == 'init':
            g = s.use(env[r[1]], 'grant'); d = env[r[2]]
            if d.done: raise UB('init in finalized domain')
            fs = s.structs[g[0]]; vals = [s.e(e, env) for e in r[3]]
            n = Node(g[0], d, {f: v for (f, _), v in zip(fs, vals)}); n.g = g
            for m in s.links(n): s.ref(m, 1)
            d.live += 1; s.heap.append(n); s.audit(); return 'yield', [n]
        if k == 'call': return 'yield', s.call(r[1], [s.e(e, env) for e in r[2]])
        if k == 'loop':
            vs = [s.e(e, env) for _, e in r[1]]
            while True:
                x = s.block(r[2], {**env, **{n: v for (n, _), v in zip(r[1], vs)}})
                if x[0] == 'break': return 'yield', x[1]
                if x[0] == 'return': return x
                vs = x[1]
        if k == 'if': return s.sub(r[2] if s.e(r[1], env) else r[3], env)
        if k == 'match':
            v = s.e(r[1], env)
            return s.sub(r[2], env) if v is None else s.sub(r[4], {**env, r[3]: v})
        if k == 'alloc':
            s.n += 1
            if s.n in s.fail: return s.sub(r[4], env)
            s.stat['alloc'] += 1
            return s.sub(r[3], {**env, r[2]: s.grant((r[1], object()))})
        if k == 'take':
            p = s.live(env[r[1]]); fs = s.structs[p.T]
            if p.refs and not s.unchecked: s.stat['refused'] += 1; return s.sub(r[5], env)
            s.stat['take'] += 1
            p.alive = False; s.heap.remove(p); p.d.live -= 1
            for m in s.links(p): s.ref(m, -1)
            s.audit()
            e = {**env, **{n: p.f[f] for (f, _), n in zip(fs, r[2])}, r[3]: s.grant(p.g)}
            return s.sub(r[4], e)
        raise AssertionError(k)
    def call(s, f, args):
        ps, rs, b = s.fns[f]
        r = s.block(b, {n: a for (n, _), a in zip(ps, args)})
        return r[1] if r else []

RT = r'''#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef uintptr_t V;
struct NLdom { size_t live; };
#ifdef UNCHECKED            /* the two conditions become the author's promise */
#define REFS
#define REF(T,p,by) ((void)0)
#define BUSY(T,p) 0
#define LIVE(d,by) ((void)0)
#define EMPTY(d) 1
#else
#define REFS size_t refs;
#define REF(T,p,by) do { if (p) ((struct T *)(p))->refs += (size_t)(by); } while (0)
#define BUSY(T,p) (((struct T *)(p))->refs != 0)
#define LIVE(d,by) (((struct NLdom *)(d))->live += (size_t)(by))
#define EMPTY(d) (((struct NLdom *)(d))->live == 0)
#endif
#ifdef NO_UNREF             /* F's case 5: an ended node keeps its outgoing counts */
#define UNREF(T,p) ((void)0)
#else
#define UNREF(T,p) REF(T,p,-1)
#endif
#ifndef HOST
static int nl_argc, nl_at = 2; static char **nl_argv; static long nl_n;
static uint32_t nl_input(void) { return nl_at < nl_argc ? (uint32_t)strtoul(nl_argv[nl_at++], 0, 10) : 0; }
static void nl_out(uint32_t v) { printf("%u\n", v); }
static void *nl_alloc(size_t n) { return ++nl_n == atol(nl_argv[1]) ? 0 : malloc(n); }
#else
uint32_t nl_input(void); void nl_out(uint32_t); void *nl_alloc(size_t);
#endif
'''
class Gen:
    def __init__(s, ck): s.ck = ck; s.structs, s.fns = ck.prog; s.n = itertools.count(1)
    def v(s, p='v'):
        x = f'{p}{next(s.n)}'; s.decl.append(x); return x
    def program(s):
        o = [RT]
        for n, fs in s.structs.items():
            o.append(f'struct {n} {{ ' + ' '.join(('uint32_t ' if t is None else 'V ') + f + ';' for f, t in fs) + ' REFS };')
        for n, (ps, rs, b) in s.fns.items():
            s.decl = []; s.b = []; env = {p: s.v('a') for p, _ in ps}; args = [f'V {env[p]}' for p, _ in ps]
            na = len(s.decl); s.rs = rs; s.block(b, env, {})
            sig = ', '.join(args + [f'V *r{i}' for i in range(len(rs))]) or 'void'
            o.append(f'static void f_{n}({sig}) {{')
            doms = [d for d in s.decl[na:] if d[0] == 'd']
            for d in doms: o.append(f'  struct NLdom {d}s;')
            for d in s.decl[na:]: o.append(f'  V {d} = 0;')
            o += s.b + ['}']
        o.append('#ifndef HOST\nint main(int c, char **v) { nl_argc = c; nl_argv = v; f_main(); return 0; }\n#endif')
        return '\n'.join(o) + '\n'
    def p(s, x): s.b.append('  ' + x)
    def e(s, x, env):
        k = x[0]
        if k == 'int': return f'(V){x[1]}u'
        if k == 'input': return '(V)nl_input()'
        if k == 'none': return '(V)0'
        if k == 'some': return s.e(x[1], env)
        if k == 'var': return env[x[1]]
        if k == 'field': return f'(V)&((struct {s.ck.T[id(x)][0]} *){env[x[1]]})->{x[2]}'
        if k == 'load': return f'(V)*(uint32_t *){env[x[1]]}'
        if k == 'get': return f'(V)((struct {s.ck.T[id(x)][0]} *){env[x[1]]})->{x[2]}'
        a, b = (s.e(y, env) for y in x[-2:])
        if k == 'same': return f'({a} == {b})'
        return f'(V)(uint32_t)({a} {x[1]} {b})'
    def goto(s, vals, tgt, env):
        ts = [s.v('t') for _ in vals]
        for t, e in zip(ts, vals): s.p(f'{t} = {s.e(e, env)};')
        for t, d in zip(ts, tgt[1]): s.p(f'{d} = {t};')
        s.p(f'goto {tgt[0]};')
    def arity(s, b):                               # results of the block's own yields
        x = b[-1] if b else None
        if not x: return 0
        if x[0] == 'yield': return len(x[1])
        if x[0] == 'let' and x[2][0] in ('if', 'match', 'alloc', 'take'): return None
        return None
    def block(s, b, env, tg):
        env = dict(env)
        for x in b: s.stmt(x, env, tg)
    def stmt(s, x, env, tg):
        k = x[0]
        if k == 'return':
            ts = [s.v('t') for _ in x[1]]
            for t, e in zip(ts, x[1]): s.p(f'{t} = {s.e(e, env)};')
            for i, t in enumerate(ts): s.p(f'*r{i} = {t};')
            s.p('return;')
        elif k in ('yield', 'break', 'continue'): s.goto(x[1], tg[k], env)
        elif k == 'domain': d = s.v('d'); env[x[1]] = d; s.p(f'{d}s.live = 0; {d} = (V)&{d}s;')
        elif k == 'finalize': s.p(f'if (!EMPTY({env[x[1]]})) {{ fputs("leak\\n", stderr); fflush(stdout); _Exit(3); }}')
        elif k == 'free': s.p(f'free((void *){env[x[1]]});')
        elif k == 'split': env[x[2]] = env[x[3]] = env[x[1]]
        elif k == 'join': env[x[3]] = env[x[1]]
        elif k == 'out': s.p(f'nl_out((uint32_t){s.e(x[1], env)});')
        elif k == 'set':
            T, ft = s.ck.T[id(x)]; at = f'((struct {T} *){env[x[1]]})->{x[2]}'; t = s.v('t')
            s.p(f'{t} = {s.e(x[3], env)};')
            if ft: s.p(f'REF({ft}, {t}, 1); REF({ft}, {at}, -1);')
            s.p(f'{at} = {t if ft else "(uint32_t)" + t};')
        else:
            ds = [s.v() for _ in x[1]]; s.rhs(x[2], env, tg, ds); env.update(zip(x[1], ds))
    def rhs(s, r, env, tg, ds):
        k = r[0]
        if k == 'expr': s.p(f'{ds[0]} = {s.e(r[1], env)};'); return
        if k == 'init':
            T = s.ck.T[id(r)]; g = env[r[1]]; ts = [s.v('t') for _ in r[3]]
            for t, e in zip(ts, r[3]): s.p(f'{t} = {s.e(e, env)};')
            s.p(f'*(struct {T} *){g} = (struct {T}){{0}};')
            for (f, ft), t in zip(s.structs[T], ts):
                s.p(f'((struct {T} *){g})->{f} = {t if ft else "(uint32_t)" + t};' + (f' REF({ft}, {t}, 1);' if ft else ''))
            s.p(f'LIVE({env[r[2]]}, 1);')
            if ds: s.p(f'{ds[0]} = {g};')
            return
        if k == 'call':
            args = [s.e(e, env) for e in r[2]] + [f'&{d}' for d in ds]; s.p(f'f_{r[1]}({", ".join(args)});'); return
        end = f'E{next(s.n)}'
        if k == 'loop':
            top = f'L{next(s.n)}'; ps = [s.v('p') for _ in r[1]]; ts = [s.v('t') for _ in r[1]]
            for t, (_, e) in zip(ts, r[1]): s.p(f'{t} = {s.e(e, env)};')
            for q, t in zip(ps, ts): s.p(f'{q} = {t};')
            s.b.append(f'{top}:;')
            t2 = dict(tg); t2.pop('yield', None); t2['continue'] = top, ps; t2['break'] = end, ds
            s.block(r[2], {**env, **{n: q for (n, _), q in zip(r[1], ps)}}, t2)
            s.b.append(f'{end}:;'); return
        t2 = {**tg, 'yield': (end, ds)}
        def arm(b, e2): s.block(b, e2, t2); s.p(f'goto {end};')
        els = f'E{next(s.n)}'
        if k == 'if': s.p(f'if (!{s.e(r[1], env)}) goto {els};'); arm(r[2], env); b2 = r[3]
        elif k == 'match':
            q = s.v(); s.p(f'{q} = {s.e(r[1], env)}; if (!{q}) goto {els};'); arm(r[4], {**env, r[3]: q}); b2 = r[2]
        elif k == 'alloc':
            g = s.v('g'); s.p(f'{g} = (V)nl_alloc(sizeof(struct {r[1]})); if (!{g}) goto {els};')
            arm(r[3], {**env, r[2]: g}); b2 = r[4]
        else:
            T = s.ck.T[id(r)]; q = env[r[1]]; g = s.v('g'); e2 = dict(env); s.p(f'if (BUSY({T}, {q})) goto {els};')
            for (f, ft), n in zip(s.structs[T], r[2]):
                e2[n] = s.v(); s.p(f'{e2[n]} = (V)((struct {T} *){q})->{f};' + (f' UNREF({ft}, {e2[n]});' if ft else ''))
            s.p(f'{g} = {q};'); e2[r[3]] = g
            # find the domain at run time only for the counter: the header keeps no pointer to it
            s.p(f'LIVE({s.dom(r, env)}, -1);'); arm(r[4], e2); b2 = r[5]
        s.b.append(f'{els}:;'); arm(b2, env); s.b.append(f'{end}:;')
    def dom(s, r, env): return env[s.ck.D[id(r)]]

def native(ck, cases, flags=('-O2',), cc='gcc'):
    with tempfile.TemporaryDirectory() as d:
        c = d + '/x.c'; open(c, 'w').write(Gen(ck).program())
        subprocess.run([cc, '-std=c17', '-Wall', '-Wno-unused', *flags, c, '-o', d + '/x'], check=True)
        rs = []
        for inp, fail in cases:
            p = subprocess.run([d + '/x', str(fail), *map(str, inp)], capture_output=True, text=True, timeout=60)
            rs.append((p.returncode, [int(l) for l in p.stdout.split()], p.stderr))
        return rs

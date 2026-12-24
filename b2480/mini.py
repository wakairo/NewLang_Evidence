"""Throwaway model checker for #2480 (Track B). Not Pank, not product code.

One fact about the heap is used, and it holds at every program point:
  CLOSED(D): every link of a live root of D is none or a live root of D.
The checker keeps no heap shape. Its state is: which local pointer values are
live, which pairs of them are known distinct, and which grants/domains are held.
"""
import re, sys, itertools

class Reject(Exception): pass
class Syntax(Exception): pass

# ---------------------------------------------------------------- parser
TOK = re.compile(r'\s*(?://[^\n]*\n\s*)*(->|==|!=|[A-Za-z_]\w*|\d+|[{}()<>@,;:.=+\-])')
def lex(s):
    s += '\n'; i = 0; out = []
    s_end = len(s.rstrip())
    while True:
        m = TOK.match(s, i)
        if not m:
            if re.fullmatch(r'\s*(//[^\n]*\n\s*)*', s[i:]): return out
            raise Syntax('lex: ' + s[i:i+30])
        out.append(m.group(1)); i = m.end()

class P:
    def __init__(s, t): s.t = t; s.i = 0; s.exits = []
    def pk(s, k=0): return s.t[s.i+k] if s.i+k < len(s.t) else None
    def nx(s): s.i += 1; return s.t[s.i-1]
    def ex(s, x):
        if s.pk() != x: raise Syntax(f'expected {x}, got {s.t[s.i-6:s.i+4]}')
        s.i += 1
    def opt(s, x):
        if s.pk() == x: s.i += 1; return True
        return False
    def lst(s, f, end):
        r = []
        while s.pk() != end:
            r.append(f())
            if not s.opt(','): break
        s.ex(end); return r
    def program(s):
        structs, fns = {}, {}
        while s.pk():
            k = s.nx(); n = s.nx()
            if k == 'struct':
                s.ex('{'); structs[n] = s.lst(s.field, '}')
            elif k == 'fn':
                s.ex('('); ps = s.lst(lambda: (s.nx(), s.ex(':'), s.type())[::2], ')')
                rs = []
                if s.opt('->'): s.ex('('); rs = s.lst(s.type, ')')
                fns[n] = (ps, rs, s.block())
            else: raise Syntax(k)
        return structs, fns
    def field(s):
        n = s.nx(); s.ex(':')
        if s.opt('u32'): return n, None
        s.ex('link'); s.ex('<'); t = s.nx(); s.ex('>'); return n, t
    def type(s):
        k = s.nx()
        if k in ('u32', 'domain', 'set'): return (k,)      # set = domain passed by move
        if k == 'own': return 'own', s.nx()
        s.ex('<'); t = s.nx(); s.ex('>')
        if k in ('ptr', 'opt'): s.ex('@'); return k, t, s.nx()
        return k, t
    def block(s):
        s.ex('{'); r = []
        while not s.opt('}'): r.append(s.stmt())
        return r
    def atom(s):
        k = s.nx()
        if k == 'none': s.ex('<'); t = s.nx(); s.ex('>'); s.ex('@'); return 'none', t, s.nx()
        if k == 'some': s.ex('('); e = s.expr(); s.ex(')'); return 'some', e
        if k == 'input': s.ex('('); s.ex(')'); return ('input',)
        if k == 'field': s.ex('('); p = s.nx(); s.ex('.'); f = s.nx(); s.ex(')'); return 'field', p, f
        if k == 'load': s.ex('('); p = s.nx(); s.ex(')'); return 'load', p
        if k == 'same':
            s.ex('('); a = s.expr(); s.ex(','); b = s.expr(); s.ex(')'); return 'same', a, b
        if k == '(': e = s.expr(); s.ex(')'); return e
        if k.isdigit(): return 'int', int(k)
        if s.pk() == '.': s.nx(); return 'get', k, s.nx()
        return 'var', k
    def expr(s):
        a = s.atom()
        while s.pk() in ('+', '-', '==', '!=', '<'): o = s.nx(); a = ('bin', o, a, s.atom())
        return a
    def rhs(s):
        k = s.pk()
        if k == 'if':
            s.nx(); c = s.expr(); a = s.block(); s.ex('else'); return 'if', c, a, s.block()
        if k == 'match':
            s.nx(); e = s.expr(); s.ex('{'); s.ex('none'); a = s.block()
            s.ex('some'); s.ex('('); v = s.nx(); s.ex(')'); b = s.block(); s.ex('}')
            return 'match', e, a, v, b
        if k == 'alloc':
            s.nx(); t = s.nx(); s.ex('as'); g = s.nx(); a = s.block(); s.ex('else')
            return 'alloc', t, g, a, s.block()
        if k == 'take':
            s.nx(); p = s.nx(); s.ex('as'); s.ex('('); fs = s.lst(s.nx, ')'); s.ex(','); g = s.nx()
            a = s.block(); s.ex('else'); return 'take', p, fs, g, a, s.block()
        if k == 'loop':
            s.nx(); s.ex('('); ps = s.lst(lambda: (s.nx(), s.ex('='), s.expr())[::2], ')')
            return 'loop', ps, s.block()
        if k == 'init':
            s.nx(); s.ex('('); g = s.nx(); s.ex(','); d = s.nx(); s.ex(','); fs = s.lst(s.expr, ')')
            return 'init', g, d, fs
        if s.pk(1) == '(' and k not in ('some', 'input', 'same', 'field', 'load'):
            f = s.nx(); s.nx(); return 'call', f, s.lst(s.expr, ')')
        return 'expr', s.expr()
    def stmt(s):
        k = s.pk()
        if k == 'let':
            s.nx()
            if s.opt('('): ns = s.lst(s.nx, ')')
            else: ns = [s.nx()]
            s.ex('='); r = s.rhs(); s.opt(';'); return 'let', ns, r
        if k in ('yield', 'break', 'continue', 'return'): s.nx(); x = (k, s.lst(s.expr, ';')); s.exits.append(x); return x
        if k in ('domain', 'finalize', 'free'): s.nx(); n = s.nx(); s.ex(';'); return k, n
        if k == 'split': s.nx(); g = s.nx(); s.ex('as'); a = s.nx(); s.ex(','); b = s.nx(); s.ex(';'); return k, g, a, b
        if k == 'join': s.nx(); a = s.nx(); s.ex(','); b = s.nx(); s.ex('as'); g = s.nx(); s.ex(';'); return k, a, b, g
        if k == 'out': s.nx(); e = s.expr(); s.ex(';'); return k, e
        if s.pk(1) == '.':
            p = s.nx(); s.nx(); f = s.nx(); s.ex('='); e = s.expr(); s.ex(';'); return 'set', p, f, e
        r = s.rhs(); s.opt(';'); return 'let', [], r

def parse(src): return P(lex(src)).program()

# ---------------------------------------------------------------- checker
AFF = ('grant', 'acell', 'scell')
NONE = 0                                # value id of `none`: live, distinct from all
pair = lambda a, b: (a, b) if a < b else (b, a)

class St:
    __slots__ = ('live', 'dis', 'av', 'fresh', 'mate')
    def __init__(s, live=(), dis=(), av=(), fresh=(), mate=()):
        s.live, s.dis, s.av, s.fresh, s.mate = map(frozenset, (live, dis, av, fresh, mate))
    def cp(s, **k):
        n = St.__new__(St)
        for f in St.__slots__: setattr(n, f, frozenset(k[f]) if f in k else getattr(s, f))
        return n
    def key(s): return tuple(getattr(s, f) for f in St.__slots__)
    def alive(s, i): return i == NONE or i in s.live
    def differ(s, a, b): return a == NONE or b == NONE or (a != b and pair(a, b) in s.dis)

class Checker:
    """bugs: deliberately broken variants, used to test the tests."""
    def __init__(s, prog, bugs=()):
        s.prog = prog; s.structs, s.fns = prog; s.T = {}; s.D = {}; s.n = itertools.count(1); s.bugs = set(bugs)
        s.sum = {}; s.stats = {'loops': 0, 'max_passes': 0}; s.info = {}
    def check(s):
        for n, fs in s.structs.items():
            for _, t in fs:
                if t and t not in s.structs: raise Reject('TYPE unknown struct')
        for n, f in s.fns.items(): s.fn(n, f)
        if 'main' not in s.fns or s.fns['main'][0]: raise Reject('TYPE main')
        return s.stats
    def fresh(s, t, d=None):
        i = next(s.n); s.info[i] = (t, d); return i

    def ty(s, t, env):
        if t[0] in ('ptr', 'opt'):
            if t[1] not in s.structs: raise Reject('TYPE struct')
            d = env.get(t[2])
            if not d or d[0] != ('domain',): raise Reject('TYPE domain not in scope')
            return (t[0], t[1], d[1])
        if t[0] == 'own':
            d = env.get(t[1])
            if not d or d[0] != ('domain',): raise Reject('TYPE domain not in scope')
            return 'own', d[1]
        if t[0] in AFF and t[1] not in s.structs: raise Reject('TYPE struct')
        return t
    def fn(s, name, f):
        ps, rs, body = f; env = {}; st = St(); av = set(); live = set()
        for n, t in ps:                       # domains first, so types may name them
            if n in env: raise Reject('TYPE duplicate')
            if t[0] in ('domain', 'set'):
                env[n] = (('domain',), s.fresh('dom'))
                if t[0] == 'set': av.add(env[n][1])
        pid = []
        for n, t in ps:
            if t[0] not in ('domain', 'set'):
                t = s.ty(t, env); i = s.fresh(*t[1:3]) if t[0] in ('ptr', 'opt') else s.fresh(t[0])
                env[n] = (t, i)
                if t[0] in AFF: av.add(i)
                elif t[0] != 'u32': live.add(i)
            pid.append(env[n][1])
        s.borrowed = {env[n][1] for n, t in ps if t[0] == 'domain'}
        rty = [s.ty(t, env) for t in rs]
        if any(t[0] == 'domain' for t in rty): raise Reject('TYPE result')
        s.keep = {k for k, (n, t) in enumerate(ps) if t[0] in ('ptr', 'opt')}; s.ends = set(); s.pid = pid; s.cur = name
        rets = []
        tgt = {'return': (rets, frozenset(), rty)}
        out = s.block(body, env, st.cp(live=live, av=av), tgt)
        if out is not None:
            if rty: raise Reject('TYPE missing return')
            s.exit('return', [], env, out, tgt)
        doms = {env[n][1]: k for k, (n, t) in enumerate(ps) if t[0] in ('domain', 'set')}
        ends = set()
        for e in s.ends:
            if e[0] == 'param': ends.add(e)
            elif e[2] in doms: ends.add(('any', e[1], doms[e[2]]))
        s.sum[name] = (ps, rs, ends, s.keep if rets else set())

    # expressions: (type, id)
    def expr(s, e, env, st):
        k = e[0]
        if k == 'int' or k == 'input': return ('u32',), None
        if k == 'none': t = s.ty(('opt', e[1], e[2]), env); return t, NONE
        if k == 'var':
            if e[1] not in env: raise Reject('TYPE unknown name ' + e[1])
            return env[e[1]]
        if k == 'some':
            t, i = s.expr(e[1], env, st)
            if t[0] != 'ptr': raise Reject('TYPE some')
            return ('opt',) + t[1:], i
        if k == 'get':
            t, i = s.expr(('var', e[1]), env, st); ft = s.field(t, e[2]); s.need(st, i); s.T[id(e)] = t[1], ft
            if ft is None: return ('u32',), None
            j = s.fresh(ft, t[2]); s.born.add(j)          # CLOSED(D): the target is live
            return ('opt', ft, t[2]), j
        if k == 'field':
            t, i = s.expr(('var', e[1]), env, st); s.need(st, i)
            if s.field(t, e[2]) is not None: raise Reject('TYPE field pointer')
            j = s.fresh(t[1], t[2]); s.born.add(j); s.T[id(e)] = t[1], None
            return ('fptr',) + t[1:], j                    # dies with any node not known distinct: never known
        if k == 'load':
            t, i = s.expr(('var', e[1]), env, st)
            if t[0] != 'fptr': raise Reject('TYPE load')
            s.need(st, i); return ('u32',), None
        if k == 'same':
            (a, i), (b, j) = s.expr(e[1], env, st), s.expr(e[2], env, st)
            fp = 'fptr' in (a[0], b[0])
            if a[0] not in ('ptr', 'opt', 'fptr') or b[0] not in ('ptr', 'opt', 'fptr') or a[1:] != b[1:]: raise Reject('TYPE same')
            for x in (i, j):
                if x not in s.born: s.need(st, x)
            return ('bool',), None if fp and 'field' not in s.bugs else (i, j)   # different addresses say nothing about a part
        if k == 'bin':
            a, b = s.expr(e[2], env, st)[0], s.expr(e[3], env, st)[0]
            if a != ('u32',) or b != ('u32',): raise Reject('TYPE arithmetic')
            return (('u32',) if e[1] in '+-' else ('bool',)), None
        raise Syntax(k)
    def ev(s, e, env, st):
        s.born = set(); r = s.expr(e, env, st)
        return r, (st.cp(live=st.live | s.born) if s.born else st)
    def field(s, t, f):
        if t[0] != 'ptr': raise Reject('TYPE field of non-pointer')
        for n, x in s.structs[t[1]]:
            if n == f: return x
        raise Reject('TYPE field')
    def need(s, st, i):
        if not st.alive(i): raise Reject('LIVE value may refer to an ended node')
    def store(s, st, v, ft, d):
        t, i = v
        if ft is None:
            if t != ('u32',): raise Reject('TYPE store')
            return
        if t[0] != 'opt' or t[1] != ft: raise Reject('TYPE store')
        if t[2] != d and 'dom' not in s.bugs: raise Reject('DOMAIN link crosses domains')
        if 'store' not in s.bugs: s.need(st, i)            # keeps CLOSED(D)
    def use(s, st, v, t):
        if v[0][0] != t: raise Reject('TYPE expected ' + t)
        if v[1] not in st.av: raise Reject('AFFINE already consumed')
        return st.cp(av=st.av - {v[1]})
    def kill(s, st, i, T, d):
        """node i (or any T of d, when i is None) ended"""
        def dead(j):
            if s.info[j] != (T, d): return False
            if i is None: return True
            if 'take_self' in s.bugs: return i == j
            return not st.differ(i, j)
        if 'kill' in s.bugs: return st.cp(live=st.live - {i})
        return st.cp(live={j for j in st.live if not dead(j)})

    # edges leaving a block carry (state, values)
    def exit(s, k, vals, env, st, tgt):
        if k not in tgt: raise Reject('TYPE no target for ' + k)
        edges, known, want = tgt[k]
        vs = []
        for e in vals:
            v, st = s.ev(e, env, st); vs.append(v)
        for q, (t, i) in enumerate(vs):
            if t[0] in AFF: st = s.use(st, (t, i), t[0])
            elif t[0] == 'domain':                     # moved; its identity is part of the type
                st = s.use(st, (t, i), 'domain'); vs[q] = (('own', i), i)
            elif t[0] in ('bool', 'fptr'): raise Reject('TYPE result')
            elif t[0] != 'u32' and k == 'return': s.need(st, i)
        if 'ident' in s.bugs and k == 'continue':
            vs = [(w, w[1]) if v[0][0] == w[0] == 'own' else v for v, w in zip(vs, want)]
        if want is not None and [v[0] for v in vs] != want: raise Reject('TYPE results differ')
        if st.av - known: raise Reject('AFFINE responsibility left at exit')
        if k == 'return': s.keep = {q for q in s.keep if 'keep' in s.bugs or st.alive(s.pid[q])}
        edges.append((st, vs))
    def merge(s, edges, env, names, known_env):
        """join of finitely many edges; results get fresh identities"""
        if not edges:
            if names: pass
            return None, []
        ts = [v[0] for v in edges[0][1]]
        for st, vs in edges:
            if [v[0] for v in vs] != ts: raise Reject('TYPE results differ')
            if st.av != edges[0][0].av: raise Reject('AFFINE held on some paths only')
        for t in ts:
            if t[0] in ('ptr', 'opt') and not any(x == (('domain',), t[2]) for x in known_env.values()):
                raise Reject('TYPE domain escapes')
        ids = s.names(ts)
        return s.meet([s.carry(st, [v[1] for v in vs], ids, ts) for st, vs in edges]), s.bind(ts, ids)
    def names(s, ts):
        return [t[1] if t[0] == 'own' else s.fresh(*t[1:3]) if t[0] in ('ptr', 'opt') else s.fresh(t[0]) for t in ts]
    def bind(s, ts, ids): return [(('domain',) if t[0] == 'own' else t, i) for t, i in zip(ts, ids)]
    def carry(s, st, old, new, ts):
        """facts about the passed values, restated for the receiving names"""
        live, dis, av, fr, mate = map(set, (st.live, st.dis, st.av, st.fresh, st.mate))
        for a, n, t in zip(old, new, ts):
            if t[0] in AFF or t[0] == 'own': av.add(n)
            if t[0] not in ('ptr', 'opt'): continue
            if st.alive(a): live.add(n)
            if a in st.fresh or a == NONE: fr.add(n)
            if a == NONE: dis |= {pair(n, j) for j in st.live}
            else:
                for x, y in st.dis:
                    if x == a: dis.add(pair(n, y))
                    if y == a: dis.add(pair(n, x))
        L = list(zip(old, new, ts))
        for (a, n, t), (b, m, u) in itertools.combinations(L, 2):
            if t[0] in ('ptr', 'opt') and u[0] in ('ptr', 'opt') and (st.differ(a, b) or 'carry_dis' in s.bugs): dis.add(pair(n, m))
            if (a, b) in st.mate: mate.add((n, m))
            if (b, a) in st.mate: mate.add((m, n))
        return St(live, dis, av, fr, mate)
    def meet(s, sts):
        r = sts[0]
        for t in sts[1:]:
            r = St(r.live & t.live, r.dis & t.dis, r.av, r.fresh & t.fresh, r.mate & t.mate)
        return r

    def block(s, b, env, st, tgt):
        env = dict(env)
        for k, x in enumerate(b):
            if st is None: e = Reject('TYPE unreachable statement'); e.at = b, k; raise e
            try: st = s.stmt(x, env, st, tgt)
            except Reject as e:
                if not hasattr(e, 'at'): e.at = b, k     # innermost failing statement
                raise
        return st
    def sub(s, b, env, st, tgt, edges, known):
        t = dict(tgt); t['yield'] = (edges, known, None)
        o = s.block(b, env, st, t)
        if o is not None: s.exit('yield', [], env, o, t)
    def stmt(s, x, env, st, tgt):
        k = x[0]
        if k in ('yield', 'break', 'continue', 'return'):
            s.exit(k, x[1], env, st, tgt); return None
        if k == 'domain':
            i = s.fresh('dom'); env[x[1]] = (('domain',), i); return st.cp(av=st.av | {i})
        if k == 'finalize':
            v = s.expr(('var', x[1]), env, st)
            if v[1] in s.borrowed: raise Reject('AFFINE borrowed domain')
            st = s.use(st, v, 'domain')
            return st.cp(live={j for j in st.live if s.info[j][1] != v[1]})
        if k == 'free':
            return s.use(st, s.expr(('var', x[1]), env, st), 'grant')
        if k == 'split':
            v = s.expr(('var', x[1]), env, st); st = s.use(st, v, 'grant')
            a, b = s.fresh('acell'), s.fresh('scell')
            env[x[2]] = (('acell', v[0][1]), a); env[x[3]] = (('scell', v[0][1]), b)
            return st.cp(av=st.av | {a, b}, mate=st.mate | {(a, b)})
        if k == 'join':
            a, b = (s.expr(('var', n), env, st) for n in x[1:3])
            st = s.use(s.use(st, a, 'acell'), b, 'scell')
            if (a[1], b[1]) not in st.mate: raise Reject('BACKING allocation is not of this storage')
            g = s.fresh('grant'); env[x[3]] = (('grant', a[0][1]), g); return st.cp(av=st.av | {g})
        if k == 'out':
            v, st = s.ev(x[1], env, st)
            if v[0] != ('u32',): raise Reject('TYPE out')
            return st
        if k == 'set':
            t, i = s.expr(('var', x[1]), env, st); ft = s.field(t, x[2]); s.need(st, i); s.T[id(x)] = t[1], ft
            v, st = s.ev(x[3], env, st); s.store(st, v, ft, t[2]); return st
        assert k == 'let'
        st, vs = s.rhs(x[2], env, st, tgt)
        if st is None: return None
        if len(vs) != len(x[1]): raise Reject('TYPE arity')
        for n, v in zip(x[1], vs):
            if v[0][0] in AFF and x[2][0] == 'expr':        # whole move under a new name
                st = s.use(st, v, v[0][0]); st = st.cp(av=st.av | {v[1]}); 
                env.pop(x[2][1][1], None)
            env[n] = v
        return st
    def rhs(s, r, env, st, tgt):
        k = r[0]
        if k == 'expr':
            v, st = s.ev(r[1], env, st)
            if v[0][0] in ('bool', 'domain'): raise Reject('TYPE let')
            return st, [v]
        if k == 'init':
            g = s.expr(('var', r[1]), env, st); d = s.expr(('var', r[2]), env, st)
            if d[0] != ('domain',) or (d[1] not in st.av and d[1] not in s.borrowed): raise Reject('AFFINE domain')
            st = s.use(st, g, 'grant'); T = s.T[id(r)] = g[0][1]; fs = s.structs[T]
            if len(fs) != len(r[3]): raise Reject('TYPE fields')
            for (_, ft), e in zip(fs, r[3]):
                v, st = s.ev(e, env, st); s.store(st, v, ft, d[1])
            p = s.fresh(T, d[1])
            return st.cp(live=st.live | {p}, fresh=st.fresh | {p},
                         dis=st.dis if 'm2' in s.bugs else st.dis | {pair(p, j) for j in st.live}), [(('ptr', T, d[1]), p)]
        if k == 'call': return s.call(r, env, st)
        if k == 'loop': return s.loop(r, env, st, tgt)
        edges = []; known = st.av
        if k == 'if':
            c, st = s.ev(r[1], env, st)
            if c[0] != ('bool',): raise Reject('TYPE condition')
            s.sub(r[2], env, st, tgt, edges, known)
            e = st
            if c[1] and NONE not in c[1] and c[1][0] != c[1][1]: e = st.cp(dis=st.dis | {pair(*c[1])})
            s.sub(r[3], env, e, tgt, edges, known)
        elif k == 'match':
            v, st = s.ev(r[1], env, st)
            if v[0][0] != 'opt': raise Reject('TYPE match')
            s.sub(r[2], env, st, tgt, edges, known)
            q = v[1]
            if q == NONE: q = s.fresh(*v[0][1:])            # arm is dead; keep it uninformative
            if 'birth' in s.bugs: st = st.cp(live=st.live | {q})
            s.sub(r[4], {**env, r[3]: (('ptr',) + v[0][1:], q)}, st, tgt, edges, known)
        elif k == 'alloc':
            if r[1] not in s.structs: raise Reject('TYPE struct')
            g = s.fresh('grant')
            s.sub(r[3], {**env, r[2]: (('grant', r[1]), g)}, st.cp(av=st.av | {g}), tgt, edges, known)
            s.sub(r[4], env, st, tgt, edges, known)
        elif k == 'take':
            t, p = s.expr(('var', r[1]), env, st)
            if t[0] != 'ptr': raise Reject('TYPE take')
            s.need(st, p); T, d = t[1:]; s.T[id(r)] = T; s.D[id(r)] = next(n for n, v in env.items() if v == (('domain',), d)); fs = s.structs[T]
            if len(fs) != len(r[2]): raise Reject('TYPE fields')
            if p in s.pid: s.ends.add(('param', s.pid.index(p)))
            elif p not in st.fresh: s.ends.add(('any', T, d))
            a = s.kill(st, p, T, d); e2 = dict(env); g = s.fresh('grant'); new = set()
            for (_, ft), n in zip(fs, r[2]):
                if ft is None: e2[n] = (('u32',), None)
                else:
                    # nothing (not even p itself) linked to p, so p's own links are live
                    j = s.fresh(ft, d); new.add(j); e2[n] = (('opt', ft, d), j)
            e2[r[3]] = (('grant', T), g)
            s.sub(r[4], e2, a.cp(live=a.live | new, av=a.av | {g}), tgt, edges, known)
            s.sub(r[5], env, st, tgt, edges, known)
        else: raise Syntax(k)
        return s.merge(edges, env, None, env)
    def call(s, r, env, st):
        if r[1] not in s.sum: raise Reject('TYPE unknown or recursive function')
        ps, rs, ends, keep = s.sum[r[1]]
        if len(ps) != len(r[2]): raise Reject('TYPE arity')
        vs = []; dm = {}
        for (n, t), e in zip(ps, r[2]):
            v, st = s.ev(e, env, st); vs.append(v)
            if t[0] in ('domain', 'set'):
                if v[0] != ('domain',) or (t[0] == 'set' and v[1] not in st.av) or (v[1] not in st.av and v[1] not in s.borrowed): raise Reject('AFFINE domain')
                if v[1] in dm.values() and 'alias' not in s.bugs: raise Reject('DOMAIN same domain passed twice')
                dm[n] = v[1]
        sub = lambda t: t[:2] + (dm[t[2]],) if t[0] in ('ptr', 'opt') else ('own', dm[t[1]]) if t[0] == 'own' else t
        for (n, t), v in zip(ps, vs):
            if t[0] == 'domain': continue
            if t[0] == 'set': st = s.use(st, v, 'domain'); continue
            if v[0] != sub(t): raise Reject('DOMAIN or TYPE argument mismatch')
            if t[0] in AFF: st = s.use(st, v, t[0])
            elif t[0] != 'u32': s.need(st, v[1])
        kept = {vs[q][1] for q in keep} & st.live
        if 'effect' not in s.bugs:
            for e in ends:
                if e[0] == 'param':
                    t, i = vs[e[1]]
                    if i == NONE: continue
                    if i in s.pid: s.ends.add(('param', s.pid.index(i)))
                    elif i not in st.fresh: s.ends.add(('any',) + t[1:])
                    st = s.kill(st, i, *t[1:])
                else:
                    d = vs[e[2]][1]; s.ends.add(('any', e[1], d)); st = s.kill(st, None, e[1], d)
        st = st.cp(live=st.live | kept)
        out = []; live = set(); av = set(); rs = [sub(t) for t in rs]
        for (n, t), v in zip(ps, vs):                 # a set that does not come back is gone
            if t[0] == 'set' and ('own', v[1]) not in rs:
                st = st.cp(live={j for j in st.live if s.info[j][1] != v[1]})
        for t in rs:
            if t[0] == 'own': av.add(t[1]); out.append((('domain',), t[1])); continue
            i = s.fresh(*t[1:3]) if t[0] in ('ptr', 'opt') else s.fresh(t[0])
            if t[0] in AFF: av.add(i)
            elif t[0] != 'u32': live.add(i)
            out.append((t, i))
        return st.cp(live=st.live | live, av=st.av | av), out
    def loop(s, r, env, st, tgt):
        vs = []
        for n, e in r[1]:
            v, st = s.ev(e, env, st); vs.append(v)
            if v[0][0] in AFF: st = s.use(st, v, v[0][0])
            elif v[0][0] == 'domain': st = s.use(st, v, 'domain'); vs[-1] = (('own', v[1]), v[1])
            elif v[0][0] in ('bool', 'fptr'): raise Reject('TYPE loop parameter')
        ts = [v[0] for v in vs]; base = st.av
        ids = s.names(ts); own = {i for t, i in zip(ts, ids) if t[0] == 'own'}
        e2 = {**env, **{n: b for (n, _), b in zip(r[1], s.bind(ts, ids))}}
        H = s.carry(st, [v[1] for v in vs], ids, ts); passes = 0
        if 'm2' in s.bugs: H = H.cp(dis=())
        while True:                         # facts only shrink: at most |facts|+1 passes
            passes += 1; cont, brk = [], []
            t = dict(tgt); t.pop('yield', None)
            t['continue'] = (cont, base, ts); t['break'] = (brk, base, None)
            if s.block(r[2], e2, H, t) is not None: raise Reject('TYPE loop body falls through')
            for c, _ in cont:
                if c.av != base: raise Reject('AFFINE outer responsibility changed in loop')
            if 'back' in s.bugs: break
            back = []
            for c, a in cont:
                # the previous iteration's parameters are gone; forget their facts first
                me = set(ids) - own; f = s.carry(c, [v[1] for v in a], [i if i in own else -1 - i for i in ids], ts)
                re_ = lambda i: -1 - i if i < 0 else i
                back.append(St({re_(i) for i in f.live if i not in me},
                               {pair(re_(x), re_(y)) for x, y in f.dis if x not in me and y not in me},
                               {re_(i) for i in f.av if i not in me}, {re_(i) for i in f.fresh if i not in me},
                               {(re_(x), re_(y)) for x, y in f.mate if x not in me and y not in me}))
            N = s.meet([H] + back)
            if N.key() == H.key(): break
            H = N
        s.stats['loops'] += 1; s.stats['max_passes'] = max(s.stats['max_passes'], passes)
        out, vals = s.merge(brk, env, None, env)
        if 'cap' in s.bugs and out:           # F's case 7: pointers the body never names are left out of the header
            text = repr(r[2]); out = out.cp(live=out.live | {v[1] for n, v in env.items() if repr(n) not in text and v[1] in st.live})
        return out, vals

def check(src, bugs=()):
    try: return True, Checker(parse(src) if isinstance(src, str) else src, bugs).check()
    except Reject as e: return False, str(e)

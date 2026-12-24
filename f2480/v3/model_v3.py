#!/usr/bin/env python3
"""Track F / #2480: independent model of candidate 1 (counted links), third version of the rules.

Adds to f2480_model.py: a bound try_release result that is tested later, ptrs in scope of a
loop that the loop never mentions, and (--sets-apart) nodes of two known sets being distinct.
Third version: a new node differs from every live node, a body that a library call repeats
(`each`, as consume_array does), and after every statement each remaining fact is checked
against the heap (J). It accepts everything the third version accepts, and more: it keeps
facts on the false edge and through a loop inside a function.

A random, structured program (sequence, IF, loop, call) is accepted or rejected by an
abstract checker that tracks one fact, "this ptr denotes a live node of set S".
Every accepted program is then executed on a concrete heap that reuses addresses.
A program that is accepted and breaks the promise is a counterexample.

Each entry of RULES is one reading of the draft. With every rule on, the checker is the
repaired reading. Turning a single rule off shows what that rule is needed for.
This models the draft's text only. It does not run the Pank compiler.
"""
import argparse, itertools, random, sys

RULES = {
 'dec_out':   'try_release subtracts the counts of the links the released node held',
 'kill_call': 'a call that may release also ends the facts of ptrs that are not arguments',
 'by_ident':  'facts name the identity of the set, not the place that holds it',
 'at_read':   'the fact of a link that was read starts at the read, and a release ends it',
 'root_only': 'addr inequality separates two ptrs only when both denote whole nodes',
 'pend_kill': 'a later release also ends the facts kept for the false edge of an earlier one',
 'loop_env':  'releases in a loop also end the facts of ptrs in scope that the loop never mentions',
 'each_head': 'a body repeated by consume_array is checked like a loop',
 'fresh_live': 'a new node is known to differ only from ptrs that still have a fact',
 'same_set':  'set_link requires the written node to belong to the same set',
}
PRECISE = False   # --precise: the summary also says when a call releases arguments only
SETS_APART = False
TRACE = {}
K = ['k0', 'k1']
P, O, PL, F = ['p0','p1','p2','p3'], ['o0','o1'], ['a','b'], [0, 1]
fresh = itertools.count(1).__next__

class Reject(Exception): pass
class Stop(Exception): pass            # the other edge of a test: leave the program
class Broken(Exception): pass

# ---------- abstract state ----------
class Abs:
    def __init__(s):
        s.place = {'a': fresh(), 'b': fresh()}
        s.v = {}                       # var -> (value id, set or None, is whole node)
        s.diff = set(); s.loan = frozenset(); s.released = frozenset(); s.pend = {}
    def copy(s):
        n = Abs.__new__(Abs)
        n.place, n.v, n.diff, n.loan, n.released = dict(s.place), dict(s.v), set(s.diff), s.loan, s.released
        n.pend = dict(s.pend); return n

def key(st, place, R): return st.place[place] if R['by_ident'] else place

def need(st, p, place, R, whole=True):
    x = st.v.get(p)
    if not x or x[1] is None or x[1] != key(st, place, R) or (whole and not x[2]): raise Reject
    return x

def ended(st, x, facts, R):
    out = dict(facts)
    for q, y in facts.items():
        if q in O and not R['at_read']: continue
        apart = frozenset((x[0], y[0])) in st.diff and y[0] != x[0]
        if SETS_APART and x[1] is not None and y[1] is not None and x[1] != y[1]: apart = True
        if not apart: out[q] = (y[0], None, y[2])
    return out

def kill(st, x, R):
    st.v = ended(st, x, st.v, R)
    if R['pend_kill']: st.pend = {k: (e, ended(st, x, f, R)) for k, (e, f) in st.pend.items()}

def mentioned(prog):
    out = set()
    for s in prog:
        for x in s:
            if isinstance(x, list): out |= mentioned(x)
            elif isinstance(x, str): out.add(x)
    return out

def join(a, b):
    n = a.copy(); n.diff = a.diff & b.diff; n.released = a.released | b.released
    for k in PL:
        if a.place[k] != b.place[k]: n.place[k] = fresh()
    n.pend = {k: a.pend[k] for k in set(a.pend) & set(b.pend) if a.pend[k] == b.pend[k]}
    n.v = {}
    for q in set(a.v) & set(b.v):
        x, y = a.v[q], b.v[q]
        n.v[q] = (x[0] if x[0] == y[0] else fresh(), x[1] if x[1] == y[1] else None, x[2] and y[2])
    return n

def same(a, b):
    return all(a.place[k] == b.place[k] for k in PL) and set(a.v) == set(b.v) and \
        all(a.v[q][1:] == b.v[q][1:] for q in a.v)

def check(st, prog, R):
    for s in prog:
        st = step(st, s, R); TRACE[id(s)] = st
    return st

def step(st, s, R):
    st = st.copy(); op = s[0]
    if op == 'add':
        new = fresh()
        st.diff |= {frozenset((new, y[0])) for y in st.v.values() if y[1] is not None or not R['fresh_live']}
        st.v[s[1]] = (new, key(st, s[2], R), True)
    elif op == 'copy':
        if s[2] not in st.v: raise Reject
        st.v[s[1]] = st.v[s[2]]
    elif op == 'get':
        _, o, p, f, pl = s; need(st, p, pl, R)
        st.v[o] = (fresh(), key(st, pl, R), True)
    elif op == 'unwrap':
        if s[2] not in st.v: raise Reject
        st.v[s[1]] = st.v[s[2]]
    elif op == 'set':
        _, p, f, q, pl = s
        if R['same_set']: need(st, p, pl, R)
        else:
            x = st.v.get(p)
            if not x or x[1] is None or not x[2]: raise Reject
        if q: need(st, q, pl, R)
    elif op == 'inner':
        x = need(st, s[2], s[3], R); st.v[s[1]] = (fresh(), x[1], False)
    elif op == 'use':
        need(st, s[1], s[2], R, whole=False)
    elif op == 'ne':
        x, y = st.v.get(s[1]), st.v.get(s[2])
        if not x or not y or x[1] is None or y[1] is None or x[0] == y[0]: raise Reject
        if (x[2] and y[2]) or not R['root_only']: st.diff.add(frozenset((x[0], y[0])))
    elif op in ('rel', 'relf'):
        _, p, pl = s
        if pl in st.loan: raise Reject
        x = need(st, p, pl, R)
        if op == 'rel': st.released |= {x[0]}; kill(st, x, R)
    elif op == 'relb':
        _, k, p, pl = s
        if pl in st.loan: raise Reject
        x = need(st, p, pl, R); before = dict(st.v)
        st.released |= {x[0]}; kill(st, x, R); st.pend[k] = (fresh(), before)
    elif op == 'iffalse':
        if s[1] not in st.pend: raise Reject
        for q, y in st.pend[s[1]][1].items():
            if q in st.v and st.v[q][0] == y[0]: st.v[q] = y
    elif op == 'swap':
        if st.loan: raise Reject
        st.place['a'], st.place['b'] = st.place['b'], st.place['a']
    elif op == 'loan':
        _, p, pl, body = s; need(st, p, pl, R, whole=False)
        old = st.loan; st.loan = old | {pl}; st = check(st, body, R).copy(); st.loan = old
    elif op == 'if':
        st = join(check(st, s[1], R), check(st, s[2], R))
    elif op == 'each' and not R['each_head']:
        st = check(st, s[1], R)
    elif op in ('loop', 'each'):
        h = st.copy(); h.diff = set(); h.pend = {}
        for _ in range(60):
            e = check(h, s[1], R); n = join(h, e); n.diff = set(); n.pend = {}
            if same(n, h): break
            h = n
        else: raise Reject
        if not R['loop_env']:
            for q in set(st.v) - mentioned(s[1]): n.v[q] = st.v[q]
        st = n
    elif op == 'call':
        # The body is checked once, from the signature: arguments are members, nothing is known apart.
        _, args, body = s
        if st.loan: raise Reject
        f = Abs()
        for (q, pl) in args:
            need(st, q, pl, R); f.v[q] = (fresh(), key(f, pl, R), True)
        ident = dict(f.place); entry = {f.v[q][0]: st.v[q] for q, _ in args}; g = check(f, body, R)
        names = {q for q, _ in args}
        back = {ident[k]: st.place[k] for k in PL}
        only_args = PRECISE and g.released <= set(entry)
        if g.released and R['kill_call']:
            if only_args:
                for i in g.released: kill(st, entry[i], R)
            else:
                for q, y in list(st.v.items()):
                    if q not in names: st.v[q] = (y[0], None, y[2])
                if R['pend_kill']: st.pend = {}
        for q in names:
            x = g.v[q]; t = x[1]
            if R['by_ident']: t = back.get(t)
            elif t is not None: t = x[1]
            st.v[q] = (fresh(), t, x[2])
        if R['by_ident']: st.place = {k: back.get(g.place[k], fresh()) for k in PL}
        st.released |= {entry[i][0] for i in g.released} if only_args else (g.released and {0})
    return st

# ---------- concrete execution ----------
class Node:
    __slots__ = 'home addr link count live'.split()

class Heap:
    def __init__(s, R, rng):
        s.R, s.rng, s.nodes, s.free, s.top = R, rng, [], [], 0
        s.place = {'a': 'A', 'b': 'B'}; s.v = {}
    def node(s, p, pl):
        n, whole = s.v[p]
        if not n.live: raise Broken('use after free')
        if n.home != s.place[pl]: raise Broken('ptr used under the wrong set')
        return n
    def audit(s):
        c = {}
        for n in s.nodes:
            if n.live:
                for t in n.link:
                    if t is None: continue
                    if not t.live: raise Broken('live node links to a freed node')
                    if t.home != n.home: raise Broken('link crosses sets')
                    c[t] = c.get(t, 0) + 1
        for n in s.nodes:
            if n.live and n.count != c.get(n, 0): raise Broken('count differs from the number of links')

    def facts(s, st):
        for q, (_, who, whole) in st.v.items():
            if who is None or s.v.get(q) is None: continue
            n = s.v[q][0]
            for k in PL:
                if who == (st.place[k] if s.R['by_ident'] else k) and (not n.live or n.home != s.place[k]):
                    raise Broken('a remaining fact is false')
        for x, y in itertools.combinations([q for q in st.v if s.v.get(q)], 2):
            if st.v[x][1] is not None and st.v[y][1] is not None and frozenset((st.v[x][0], st.v[y][0])) in st.diff:
                if s.v[x] == s.v[y]: raise Broken('two ptrs said to differ are the same node')

def run(h, prog):
    for s in prog:
        act(h, s); h.audit()
        if id(s) in TRACE: h.facts(TRACE[id(s)])

def act(h, s):
    op = s[0]
    if op == 'add':
        if h.rng.random() < .05: raise Stop      # allocation failure, None edge
        n = Node(); n.home = h.place[s[2]]; n.link = [None, None]; n.count = 0; n.live = True
        if h.free: n.addr = h.free.pop()
        else: h.top += 16; n.addr = h.top
        h.nodes.append(n); h.v[s[1]] = (n, True)
    elif op == 'copy': h.v[s[1]] = h.v[s[2]]
    elif op == 'get':
        t = h.node(s[2], s[4]).link[s[3]]; h.v[s[1]] = None if t is None else (t, True)
    elif op == 'unwrap':
        if h.v[s[2]] is None: raise Stop
        h.v[s[1]] = h.v[s[2]]
    elif op == 'set':
        _, p, f, q, pl = s
        n = h.v[p][0]
        if not n.live: raise Broken('use after free')
        t = h.node(q, pl) if q else None
        if n.link[f]: n.link[f].count -= 1
        n.link[f] = t
        if t: t.count += 1
    elif op == 'inner': h.v[s[1]] = (h.node(s[2], s[3]), False)
    elif op == 'use': h.node(s[1], s[2])
    elif op == 'ne':
        a = [n.addr + (0 if w else 8) for n, w in (h.v[s[1]], h.v[s[2]])]
        if a[0] == a[1]: raise Stop
    elif op in ('rel', 'relf'):
        n = h.node(s[1], s[2])
        if n.count:
            if op == 'rel': raise Stop
            return
        if op == 'relf': raise Stop
        if h.R['dec_out']:
            for t in n.link:
                if t: t.count -= 1
        n.live = False; h.free.append(n.addr)
    elif op == 'relb':
        n = h.node(s[2], s[3]); h.v[s[1]] = not n.count
        if not n.count:
            for t in n.link:
                if t and h.R['dec_out']: t.count -= 1
            n.live = False; h.free.append(n.addr)
    elif op == 'iffalse':
        if h.v[s[1]]: raise Stop
    elif op == 'swap': h.place['a'], h.place['b'] = h.place['b'], h.place['a']
    elif op == 'loan':
        n = h.node(s[1], s[2]); run(h, s[3])
        if not n.live: raise Broken('node freed while a ref to it is live')
    elif op == 'if': run(h, s[1] if h.rng.random() < .5 else s[2])
    elif op == 'loop':
        for _ in range(h.rng.randrange(4)): run(h, s[1])
    elif op == 'each':
        for _ in range(2): run(h, s[1])
    elif op == 'call':
        keep = h.v; names = [q for q, _ in s[1]]; h.v = {q: keep[q] for q in names}
        run(h, s[2]); out = h.v; h.v = keep
        for q in names: h.v[q] = out[q]

# ---------- generation: keep only statements the checker accepts ----------
def cand(st, rng, depth, R):
    have = [q for q in P if q in st.v] or ['p0']; r = rng.choice
    ops = ['add']*4+['copy','get','get','unwrap','unwrap']+['set']*6+['ne']*3+['rel']*5+['relf','use','use','use','inner','swap']+['relb']*3+['iffalse']*3
    if depth: ops += ['loan','if','loop','each','call','call']
    op = r(ops); pl = r(PL)
    if op == 'add': return (op, r(P), pl)
    if op == 'copy': return (op, r(P), r(have))
    if op == 'get': return (op, r(O), r(have), r(F), pl)
    if op == 'unwrap': return (op, r(P), r(O))
    if op == 'set': return (op, r(have), r(F), r(have+[None]*2), pl)
    if op == 'ne': return (op, r(have), r(have))
    if op in ('rel','relf','use'): return (op, r(have), pl)
    if op == 'relb': return (op, r(K), r(have), pl)
    if op == 'iffalse': return (op, r(K))
    if op == 'inner': return (op, r(P), r(have), pl)
    if op == 'swap': return (op,)
    if op == 'loan':
        t = st.copy(); t.loan |= {pl}; return (op, r(have), pl, gen(t, rng, depth-1, R))
    if op == 'if': return (op, gen(st, rng, depth-1, R), gen(st, rng, depth-1, R))
    if op in ('loop', 'each'):
        t = st.copy(); t.diff = set(); return (op, gen(t, rng, depth-1, R))
    names = rng.sample(have, min(len(have), rng.randrange(1, 3)))
    args = [(q, r(PL)) for q in names]; f = Abs()
    for q, k in args: f.v[q] = (fresh(), key(f, k, R), True)
    return (op, args, gen(f, rng, depth-1, R))

def gen(st, rng, depth, R, n=None):
    out = []; n = n or rng.randrange(1, 6)
    for _ in range(n * 6):
        if len(out) >= n: break
        s = cand(st, rng, depth, R)
        try: st = step(st, s, R)
        except Reject: continue
        out.append(s)
    return out

def bad(prog, R, seeds):
    TRACE.clear()
    try: check(Abs(), prog, R)
    except Reject: return None
    for sd in seeds:
        try: run(Heap(R, random.Random(sd)), prog)
        except Stop: pass
        except Broken as e: return str(e)
    return None

def shrink(prog, R, why, seeds):
    def smaller(p):
        for i in range(len(p)):
            yield p[:i] + p[i+1:]
            s = p[i]
            for j, x in enumerate(s):
                if isinstance(x, list) and s[0] in ('loan','if','loop','each','call') and not (s[0]=='call' and j==1):
                    if s[0] != 'call': yield p[:i] + x + p[i+1:]
                    for y in smaller(x): yield p[:i] + [s[:j] + (y,) + s[j+1:]] + p[i+1:]
    go = True
    while go:
        go = False
        for q in smaller(prog):
            if bad(q, R, seeds) == why: prog = q; go = True; break
    return prog

def show(p, ind='    '):
    for s in p:
        subs = [x for j, x in enumerate(s) if isinstance(x, list) and not (s[0]=='call' and j==1)]
        print(ind + ' '.join(str(x) for x in s if not any(x is y for y in subs)))
        for i, x in enumerate(subs):
            if i: print(ind + 'else')
            show(x, ind + '    ')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--programs', type=int, default=20000); ap.add_argument('--seed', type=int, default=2480)
    ap.add_argument('--off', choices=list(RULES), action='append', default=[])
    ap.add_argument('--precise', action='store_true')
    ap.add_argument('--sets-apart', action='store_true')
    a = ap.parse_args(); PRECISE = a.precise; SETS_APART = a.sets_apart; R = {k: k not in a.off for k in RULES}
    rng = random.Random(a.seed); found = {}; ran = rels = 0; ops = {}
    for i in range(a.programs):
        prog = gen(Abs(), rng, 2, R, n=14); seeds = range(12)
        try: check(Abs(), prog, R)
        except Reject: continue
        ran += 1
        def walk(p):
            for s in p:
                ops[s[0]] = ops.get(s[0], 0) + 1
                for j, x in enumerate(s):
                    if isinstance(x, list) and not (s[0]=='call' and j==1): walk(x)
        walk(prog)
        why = bad(prog, R, seeds)
        if why:
            q = shrink(prog, R, why, seeds)
            c = found.setdefault(why, [0, q]); c[0] += 1
            if len(str(q)) < len(str(c[1])): c[1] = q
            if a.off and sum(x[0] for x in found.values()) >= 40: break
    print('seed:', a.seed, '| precise:', a.precise, '| sets apart:', a.sets_apart, '| off:', a.off or 'none', '| accepted programs run:', ran, '| broken:', {k: v[0] for k, v in found.items()})
    print('statements:', dict(sorted(ops.items())))
    for why, (n, q) in found.items(): print('  smallest for "%s":' % why); show(q)
    sys.exit(bool(found) and not a.off)

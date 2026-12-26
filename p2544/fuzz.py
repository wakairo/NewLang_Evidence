"""fuzz.py COMPILER SEED COUNT [--break]: random bodies that carry owners in
sums, compared with an interpreter on every path: value, order of allocations
and releases, one failing allocation at a time.  --break damages one duty or
one index; a program that is wrong on some real path must be refused."""
import collections, itertools, os, random, re, subprocess, sys, tempfile, copy
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
CC, SEED, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); BREAK = "--break" in sys.argv
H = "HeapArray<u8>"
TYPES = {"S": [("A", None), ("B", "H"), ("C", "P"), ("D", "u32"), ("E", "H"), ("F", "T")],
         "R": [("Done", "u32"), ("Back", "P")],
         "OH": [("None", None), ("Some", "H")], "OP": [("None", None), ("Some", "P")]}
NAME = {"H": H, "P": "Pack", "T": "Two", "S": "Sent", "R": "Reply", "OH": f"Option<{H}>", "OP": "Option<Pack>", "u32": "u32"}
SUMS = tuple(TYPES); PRODUCTS = ("P", "T")
PRE = f"""struct Pack {{ data: {H}, used: usize }}
struct Two {{ left: {H}, right: {H} }}
sum Sent {{ A, B({H}), C(Pack), D(u32), E({H}), F(Two), }}
sum Reply {{ Done(u32), Back(Pack), }}
fn poke(q: span<write,u8>, i: usize, v: u8) -> unit {{ if (i < len(q)) {{ store(element(q, i), v) }} else {{ unit }} }}
fn peek(q: span<read,u8>, i: usize) -> u8 {{ if (i < len(q)) {{ read(element(q, i)) }} else {{ u8(250) }} }}
"""
class Gen:
    def __init__(g, r): g.r, g.n, g.fun, g.inloop = r, 0, None, False
    def new(g, p="v"): g.n += 1; return f"{p}{g.n}"
    # own: ordered dict name->(type, known length or None) that this block must finish.
    # see: names that it can read only.
    def free(g, own, x):
        """statements that end the owner x"""
        t = own.pop(x); r = g.r
        if t == "H": return [("release", x)]
        if t == "P": a = g.new(); return [("open", t, x, [a]), ("release", a)]
        if t == "T":
            a, b = g.new(), g.new(); l = [("release", a), ("release", b)]; r.shuffle(l); return [("open", t, x, [a, b])] + l
        return [g.match(x, t, None, {}, {}, 0)]
    def match(g, x, t, res, own, see, depth):
        """own: what every normal arm must finish too"""
        arms = []
        for v, p in TYPES[t]:
            k = g.new("k") if p else None; mine = dict(own)
            if p and p != "u32": mine[k] = p
            body, tail = g.block(mine, dict(see), depth - 1, res, k if p == "u32" else None)
            arms.append((v, k, body, tail))
        return ("match", x, t, arms, res)
    def make(g, own, t, out):
        """a value of type t from the owners at hand; may allocate."""
        r = g.r
        if t == "u32": return ("num", r.randrange(9))
        if t in SUMS:
            v, p = r.choice(TYPES[t])
            return ("ctor", t, v, g.make(own, p, out) if p else None)
        have = [x for x in own if own[x] == t]
        if have and r.random() < .8: x = r.choice(have); own.pop(x); return ("var", x)
        if t == "H": x = g.new(); out.append(("alloc", x, r.randrange(1, 5), list(own.items()))); return ("var", x)
        if t == "P": return ("pack", t, [g.make(own, "H", out)])
        a = g.make(own, "H", out); b = g.make(own, "H", out)
        return ("pack", t, [a, b])
    def undo(g, own):
        own = dict(own); s = []
        for x in list(own)[::-1]: s += g.end(own.pop(x), x)
        return s
    def end(g, t, x):
        """the plain way to finish x, without any other operation"""
        if t == "u32": return []
        if t == "H": return [("release", x)]
        if t in PRODUCTS:
            l = [g.new() for _ in ("a" if t == "P" else "ab")]; return [("open", t, x, l)] + [("release", y) for y in l]
        arms = []
        for v, p in TYPES[t]:
            k = g.new("k") if p else None; arms.append((v, k, g.end(p, k) if p else [], None))
        return [("match", x, t, arms, None)]
    def block(g, own, see, depth, res, num=None):
        r, s = g.r, []
        for _ in range(r.randrange(0, 4 if depth > 0 else 2)):
            k = r.random(); hs = [x for x in own if own[x] == "H"]; sums = [x for x in own if own[x] in SUMS]
            pick = r.random()
            if k < .22:
                x = g.new(); s.append(("alloc", x, r.randrange(1, 5), list(own.items()))); own[x] = "H"
            elif k < .45 and hs:
                x = r.choice(hs); i = r.randrange(4)
                s.append(("set" if pick < .5 else "get", x, i, r.randrange(1, 200), True))
            elif k < .62:
                t = r.choice(SUMS + PRODUCTS); x = g.new(); e = g.make(own, t, s); s.append(("let", x, t, e)); own[x] = t
            elif k < .72 and sums and g.fun:
                x = r.choice(sums)
                if own[x] == "S":
                    y = g.new(); own.pop(x); s.append(("call", y, x, r.randrange(3))); own[y] = "S"
            elif depth > 0:
                give = {x: own[x] for x in own if r.random() < .5}
                keep = {x: t for x, t in own.items() if x not in give}
                t = r.choice(SUMS + (None, "H", "P"))
                inner = [x for x in give if give[x] in SUMS]
                hidden = {**see, **keep}
                if r.random() < LOOP and not g.inloop:
                    g.inloop = True; early = g.early
                    g.n += 1; ix = f"i{g.n}"; seen = {**hidden, **give}
                    body = g.block({}, seen, depth - 1, None)
                    out = [("exit", r.randrange(4), r.randrange(3), g.leaving(dict(give), hidden, t, r.random() < .5)) for _ in range(r.randrange(1, 3))]
                    last = g.leaving(dict(give), hidden, t, r.random() < .3)
                    st = ("loop", ix, r.choice((0, 1, 2, 4)), out, body, last, t); g.inloop = False
                elif inner and r.random() < .7:
                    x = r.choice(inner); tt = give.pop(x); st = g.match(x, tt, t, give, hidden, depth)
                else:
                    st = ("if", r.randrange(3), g.block(dict(give), dict(hidden), depth - 1, t), g.block(dict(give), dict(hidden), depth - 1, t), t)
                own.clear(); own.update(keep)
                y = g.new() if t else None; s.append(("bind", y, st))
                if t: own[y] = t
            if num and r.random() < .5: s.append(("log", num)); 
        # An early exit has to finish what the outer blocks still hold.
        if depth >= 0 and r.random() < .15 and g.early:
            every = {**see, **own}
            if g.inmain: s.append(("ret", g.undo(every), None))
            else:
                o = []; e = g.make(every, "S", o); s.append(("ret", o + g.undo(every), e))
            return s, None
        tail = g.make(own, res, s) if res else None
        rest = dict(own); order = list(rest); r.shuffle(order)
        for x in order: s += g.free(rest, x)
        return s, tail
    def leaving(g, give, hidden, t, ret):
        """one way out of a loop: a value for the code after it, or a Return"""
        s = []
        if ret:
            every = {**hidden, **give}
            if g.inmain: return ("ret", g.undo(every), None)
            e = g.make(every, "S", s); return ("ret", s + g.undo(every), e)
        e = g.make(give, t, s) if t else None
        order = list(give); g.r.shuffle(order)
        for x in order: s += g.free(give, x)
        return ("brk", s, e)
    def program(g):
        g.early, g.inmain = True, False
        f = [("cond", 0)] and g.block({"s": "S", "h": "H"}, {}, 2, "S")
        g.fun, g.inmain = f, True
        return f, g.block({}, {}, 3, None)
def E(e):
    k = e[0]
    if k == "num": return f"u32({e[1]})"
    if k == "var": return e[1]
    if k == "ctor": return f"{NAME[e[1]]}::{e[2]}" + (f"({E(e[3])})" if e[3] else "")
    return (f"Pack {{ data: {E(e[2][0])}, used: usize(0) }}" if e[1] == "P" else f"Two {{ left: {E(e[2][0])}, right: {E(e[2][1])} }}")
class Emit:
    def __init__(m, main): m.main = main
    def stop(m): return "log" if m.main else None
    def B(m, b, d, res):
        s, t = b; p = "    " * d
        o = "".join(m.S(x, d) for x in s)
        ends = s and s[-1][0] == "ret"
        return o + ("" if ends else f"{p}{E(t) if t else 'unit'}\n")
    def S(m, s, d):
        p = "    " * d; k = s[0]
        if k == "alloc":
            undo = "".join(m.S(x, d + 2) for x in s[4]); out = m.out(s[5], d)
            return f"{p}let {s[1]} = match try_heap_array<u8>(usize({s[2]})) {{\n{p}    None => {{\n{undo}{p}        return {out};\n{p}    }}, Some(g) => {{ g }},\n{p}}};\n"
        if k == "set": return f"{p}loan_write({s[1]}) {{ |w| let q = array_span(w); " + (f"poke(q, usize({s[2]}), u8({s[3]})) }};\n" if s[4] else f"store(element(q, usize({s[2]})), u8({s[3]})) }};\n")
        if k == "get":
            rd = f"loan_read({s[1]}) {{ |w| let q = array_span(w); " + (f"peek(q, usize({s[2]})) }}" if s[4] else f"read(element(q, usize({s[2]}))) }}")
            v = f"g{id(s) % 10**9}"
            return f"{p}let {v} = {rd};\n" + (f"{p}loan_write(log) {{ |w| let z = read(w) % u32(9973); let y = z * u32(31); store(w, y + u32({v})) }};\n" if m.main else "")
        if k == "log": return f"{p}loan_write(log) {{ |w| let z = read(w) % u32(9973); let y = z * u32(31); store(w, y + {s[1]}) }};\n" if m.main else ""
        if k == "let": return f"{p}let {s[1]} = {E(s[3])};\n"
        if k == "release": return f"{p}release_heap({s[1]});\n"
        if k == "open": return f"{p}let {NAME[s[1]]} {{ " + (f"data: {s[3][0]}, used: u{s[3][0]}" if s[1] == "P" else f"left: {s[3][0]}, right: {s[3][1]}") + f" }} = {s[2]};\n"
        if k == "call": return f"{p}let {s[1]} = help({s[2]}, h_{s[1]}, c{s[3]}, c{(s[3]+1)%3}, c0, m0, m1, m2, m4);\n"
        if k == "ret": return "".join(m.S(x, d) for x in s[1]) + f"{p}return {E(s[2]) if s[2] else 'log'};\n"
        if k == "bind": return f"{p}" + (f"let {s[1]} = " if s[1] else "") + m.V(s[2], d) + ";\n"
        if k in ("match", "if"): return p + m.V(s, d) + ";\n"
        raise 1
    def out(m, e, d): return E(e) if e else "log"
    def V(m, s, d):
        p = "    " * d
        if s[0] == "loop":
            q = p + "        "
            def way(w): return "".join(m.S(x, d + 3) for x in w[1]) + (f"{q}    return {E(w[2]) if w[2] else 'log'};\n" if w[0] == "ret" else f"{q}    break {E(w[2]) if w[2] else 'unit'};\n")
            o = f"loop ({s[1]} = usize(0)) {{\n{p}    if ({s[1]} < m{s[2]}) {{\n"
            b = m.B(s[4], d + 2, None).rstrip().removesuffix("unit").rstrip() + "\n" if not (s[4][0] and s[4][0][-1][0] == "ret") else m.B(s[4], d + 2, None)
            for _, k, c, w in s[3]: o += f"{q}if ({s[1]} == usize({k})) {{\n{q}    if (c{c}) {{\n{way(w)}{q}    }} else {{ unit }}\n{q}}} else {{ unit }};\n"
            if s[4][0] and s[4][0][-1][0] == "ret": o += b
            else: o += b + f"{q}continue({s[1]} + usize(1));\n"
            return o + f"{p}    }} else {{\n{way(s[5])}{p}    }}\n{p}}}"
        if s[0] == "if": return f"if (c{s[1]}) {{\n{m.B(s[2], d+1, s[4])}{p}}} else {{\n{m.B(s[3], d+1, s[4])}{p}}}"
        return f"match {s[1]} {{\n" + "".join(f"{p}    {v}{f'({k})' if k else ''} => {{\n{m.B((b, t), d+2, s[4])}{p}    }},\n" for v, k, b, t in s[3]) + f"{p}}}"
class Num(int): pass
class Bad(Exception): pass
class Return(Exception): pass
class Run:
    def __init__(m, prog, fail): m.f, m.main = prog; m.fail, m.trace, m.count, m.log, m.live = fail, [], 0, 0, {}
    def alloc(m, n):
        m.count += 1
        if m.count == m.fail: m.trace.append(f"N{m.count}"); return None
        m.trace.append(f"A{m.count}"); m.live[m.count] = [0] * n; return m.count
    def take(m, env, x):
        v = env.get(x)
        if v is None: raise Bad(x)
        env[x] = None; return v
    def E(m, e, env):
        k = e[0]
        if k == "num": return Num(e[1])
        if k == "var": return m.take(env, e[1])
        if k == "ctor": return (e[2], m.E(e[3], env) if e[3] else None)
        return tuple(m.E(x, env) for x in e[2]) if len(e[2]) > 1 else (m.E(e[2][0], env),)
    def B(m, b, env, local=()):
        env2 = collections.ChainMap(dict(local), *(env.maps if isinstance(env, collections.ChainMap) else [env])); s, t = b
        for x in s: m.S(x, env2)
        r = m.E(t, env2) if t else 0
        for x, v in env2.maps[0].items():
            if v is not None and not isinstance(v, Num) and x[0] != "#": raise Bad("left " + x)
        return r
    def put(m, env, x, v): env.maps[0][x] = v
    def S(m, s, env):
        k = s[0]
        if k == "alloc":
            v = m.alloc(s[2])
            if v is None:
                for x in s[4]: m.S(x, env)
                m.leave(env, m.E(s[5], env) if s[5] else None)
            m.put(env, s[1], v)
        elif k in ("set", "get"):
            h = look(env, s[1])
            if h is None or h not in m.live: raise Bad("use " + s[1])
            a = m.live[h]
            if s[2] >= len(a):
                if not s[4]: raise Bad("bound")
                got = 250
            elif k == "set": a[s[2]] = s[3]
            else: got = a[s[2]]
            if k == "get": m.add(got)
        elif k == "log": m.add(look(env, s[1]))
        elif k == "let": v = m.E(s[3], env); m.put(env, s[1], v)
        elif k == "release":
            h = m.take_any(env, s[1])
            if h not in m.live: raise Bad("twice")
            del m.live[h]; m.trace.append(f"F{h}")
        elif k == "open":
            v = m.take_any(env, s[2])
            for n, x in zip(s[3], v): m.put(env, n, x)
        elif k == "call":
            v = m.take_any(env, s[2]); h = m.take_any(env, "h_" + s[1])
            c = [env["#c"][s[3]], env["#c"][(s[3] + 1) % 3], env["#c"][0]]; keep = m.inmain; m.inmain = False
            try: r = m.B(m.f, collections.ChainMap({"#c": c}), {"s": v, "h": h})
            except Return as e: r = e.args[0]
            m.inmain = keep; m.put(env, s[1], r)
        elif k == "ret":
            for x in s[1]: m.S(x, env)
            m.leave(env, m.E(s[2], env) if s[2] else None)
        elif k == "bind":
            v = m.V(s[2], env)
            if s[1]: m.put(env, s[1], v)
        elif k in ("match", "if"): m.V(s, env)
    def leave(m, env, v):
        for d in env.maps:
            for x, y in d.items():
                if y is not None and x[0] != "#" and not isinstance(y, Num):
                    raise Bad("left " + x)
        raise Return(v)
    def take_any(m, env, x):
        for d in env.maps:
            if x in d:
                v = d[x]
                if v is None: raise Bad("gone " + x)
                d[x] = None; return v
        raise Bad("none " + x)
    def V(m, s, env):
        if s[0] == "loop":
            def way(w):
                for x in w[1]: m.S(x, e)
                v = m.E(w[2], e) if w[2] else 0
                if w[0] == "ret": m.leave(e, v)
                return v
            for i in range(s[2] + 1):
                e = env.new_child({})
                if i == s[2]: v = way(s[5]); break
                v = None
                for _, k, c, w in s[3]:
                    if k == i and env["#c"][c]: v = way(w); break
                if v is not None: break
                m.B(s[4], e)
            for x, y in e.maps[0].items():
                if y is not None and not isinstance(y, Num): raise Bad("left " + x)
            return v
        if s[0] == "if": return m.B(s[2] if env["#c"][s[1]] else s[3], env)
        v = m.take_any(env, s[1])
        for name, k, b, t in s[3]:
            if name == v[0]:
                return m.B((b, t), env, {k: v[1]} if k else {})
    def add(m, v):
        if m.inmain: m.log = (m.log % 9973) * 31 + v
    def go(m, c):
        m.log, m.inmain = 0, True;
        try: m.B(m.main, collections.ChainMap({"#c": c}))
        except Return: pass
        if m.live: raise Bad("leak")
        return m.log
def look(env, x):
    for d in env.maps:
        if x in d: return d[x]
Run.take = lambda m, env, x: m.take_any(env, x)
def names(b, own, g, main, emit):
    """Second pass: replay ownership, so that every failing allocation undoes exactly what is live there."""
    s, t = b; new = []; own = dict(own)
    def use(e):
        if e is None: return
        if e[0] == "var": own.pop(e[1])
        elif e[0] == "ctor": use(e[3])
        elif e[0] == "pack": [use(x) for x in e[2]]
    def alloc(x, n):
        u = dict(own); e = None if main else ("ctor", "S", "A", None); new.append(("alloc", x, n, None, g.undo(u), e)); own[x] = "H"
    def stmts(l):
        for x in l:
            k = x[0]
            if k == "alloc": alloc(x[1], x[2])
            elif k == "let": use(x[3]); own[x[1]] = x[2]; new.append(x)
            elif k == "release": own.pop(x[1]); new.append(x)
            elif k == "open": own.pop(x[2]); [own.__setitem__(n, "H") for n in x[3]]; new.append(x)
            elif k == "call": alloc("h_" + x[1], g.r.randrange(1, 5)); own.pop(x[2]); own.pop("h_" + x[1]); own[x[1]] = "S"; new.append(x)
            elif k == "ret":
                n0 = len(new); stmts(x[1]); inner = new[n0:]; del new[n0:]; new.append(("ret", inner, x[2])); return "gone"
            elif k in ("bind", "match", "if"):
                y, st = (x[1], x[2]) if k == "bind" else (None, x)
                if st[0] == "loop":
                    def way(w):
                        nonlocal new, own
                        keep, mine = new, dict(own); new = []
                        kind, l, e = w; o2 = own; own = mine; stmts(l); use(e); own2 = own; own = o2
                        l2 = new; new = keep; return (kind, l2, e), own2
                    exits = [("exit", k2, c2, *way(w)) for _, k2, c2, w in st[3]]
                    body, ob = names(st[4], own, g, main, emit); last, ol = way(st[5])
                    st2 = ("loop", st[1], st[2], [x2[:4] for x2 in exits], body, last, st[6])
                    outs = [x2[4] for x2 in exits if x2[3][0] == "brk"] + ([ol] if last[0] == "brk" else [])
                elif st[0] == "if":
                    a, oa = names(st[2], own, g, main, emit); b2, ob = names(st[3], own, g, main, emit)
                    st2 = ("if", st[1], a, b2, st[4]); outs = [oa, ob]
                else:
                    own.pop(st[1]); arms = []; outs = []
                    for v, kk, bb, tt in st[3]:
                        p = dict(TYPES[st[2]])[v]; o = dict(own)
                        if p and p != "u32": o[kk] = p
                        (bb, tt), oo = names((bb, tt), o, g, main, emit); arms.append((v, kk, bb, tt)); outs.append(oo)
                    st2 = ("match", st[1], st[2], arms, st[4])
                live = [o for o in outs if o is not None]
                new.append(("bind", y, st2) if k == "bind" else st2)
                if not live: return "gone"
                base = set(own); own2 = {q: v for q, v in own.items() if q in live[0]}
                own.clear(); own.update(own2)
                if y: own[y] = st[-1]
            else: new.append(x)
    gone = stmts(s)
    if gone or (new and new[-1][0] == "ret"): return (new, None), None
    use(t); return (new, t), own
def dead_tail(b): return b
def build(seed):
    r = random.Random(seed); g = Gen(r)
    f, m = g.program()
    f, _ = names(f, {"s": "S", "h": "H"}, g, False, None); m, _ = names(m, {}, g, True, None)
    return [f, m], r
def text(prog, calls):
    s = PRE + "fn help(s: Sent, h: HeapArray<u8>, c0: bool, c1: bool, c2: bool, m0: usize, m1: usize, m2: usize, m4: usize) -> Sent {\n" + Emit(False).B(prog[0], 1, "S") + "}\n"
    s += "fn run(c0: bool, c1: bool, c2: bool, m0: usize, m1: usize, m2: usize, m4: usize) -> u32 {\n    let log = u32(0);\n" + Emit(True).B(prog[1], 1, None).rstrip().removesuffix("unit").rstrip() + "\n"
    ends = prog[1][0] and prog[1][0][-1][0] == "ret"
    s += ("    return log;\n" if ends else "    log\n") + "}\n"
    b = lambda v: "true" if v else "false"
    return s + "fn main() -> unit {\n" + "".join(f"    let r{i} = run({', '.join(map(b, c))}, usize(0), usize(1), usize(2), usize(4));\n" + (f"    assert(r{i} == u32({v}));\n" if v is not None else "") for i, (c, v) in enumerate(calls)) + "    unit\n}\n"
def sites(prog):
    out = []
    def w(l):
        for i, x in enumerate(l):
            if x[0] in ("release", "set", "get"): out.append((l, i))
            for y in x[1:]:
                if isinstance(y, tuple): v(y)
                if isinstance(y, list): v(y)
    def v(y):
        if isinstance(y, list):
            if y and isinstance(y[0], tuple) and isinstance(y[0][0], str) and y[0][0] in ("alloc","set","get","let","release","open","call","ret","bind","match","if","log","loop"): w(y)
            else: [v(z) for z in y if isinstance(z, (tuple, list))]
        elif isinstance(y, tuple): [v(z) for z in y if isinstance(z, (tuple, list))]
    v([b for b in prog]); return out
def damage(prog, r):
    s = sites(prog)
    if not s: return None
    l, i = r.choice(s); x = l[i]
    if x[0] == "release":
        k = r.random()
        if k < .4: del l[i]
        elif k < .7: l.insert(i, x)
        else:
            others = [y for y in l if y[0] == "release" and y != x]
            if not others: return None
            l[i] = r.choice(others)
    else: l[i] = x[:4] + (False,)
    return x[0]
def broken(prog):
    for c in itertools.product((True, False), repeat=3):
        for fail in range(12):
            try: Run(prog, fail).go(list(c))
            except Bad: return True
    return False
def one(seed):
    prog, r = build(seed)
    what = damage(prog, r) if BREAK else "right"
    if not what: return seed, "skip", ""
    if BREAK:
        for _ in range(12):
            if broken(prog): break
            prog, _r = build(seed); what = damage(prog, r)
            if not what: return seed, "skip", ""
        else: return seed, "skip", ""
    combos = list(itertools.product((True, False), repeat=3)); wrong = None; values = []
    for c in combos:
        try: values.append((c, Run(prog, 0).go(list(c))))
        except Bad as e: wrong = str(e); values.append((c, None))
        for fail in range(1, 12):
            try: Run(prog, fail).go(list(c))
            except Bad as e: wrong = wrong or f"fail{fail} {e}"
    src = text(prog, values if not wrong else [(c, None) for c in combos])
    d = Path(tempfile.gettempdir()) / f"z{os.getpid()}_{seed}"; p = d.with_suffix(".nl"); p.write_text(src)
    try:
        q = subprocess.run([CC, "--check", str(p)], capture_output=True, text=True)
        code = re.search(r"\[([A-Z0-9-]+)\]", q.stderr); code = code.group(1) if code else str(q.returncode)
        if q.returncode:
            if "internal" in q.stderr or q.returncode < 0: Path(f"zz_{seed}.nl").write_text(src); return seed, "INTERNAL", code
            if not wrong and not (BREAK and what in ("set", "get")): return seed, "refused-right", code
            return seed, "refused" + ("" if wrong else "-right-index"), code
        if wrong: Path(f"zz_{seed}.nl").write_text(src); return seed, "FALSE-ACCEPT", wrong
        g = subprocess.run([CC, str(p)], capture_output=True, text=True)
        if g.returncode: Path(f"zz_{seed}.nl").write_text(src); return seed, "C17-REFUSED", g.stderr[-90:]
        c = d.with_suffix(".c"); c.write_text(g.stdout); b = d.with_suffix(".x")
        k = subprocess.run(["gcc-14","-std=c17","-pedantic-errors","-Wall","-Wextra","-Werror","-O1",*SAN,str(c),"trace.c","-Wl,--wrap=malloc,--wrap=calloc,--wrap=free","-o",str(b)], capture_output=True, text=True)
        if k.returncode: return seed, "CC", k.stderr[:300]
        for fail in range(0, 9):
            x = subprocess.run([str(b)], capture_output=True, text=True, env=dict(os.environ, P2507_FAIL=str(fail)))
            m = Run(prog, fail); want = []
            for cc in combos: m.go(list(cc))
            got = [t.split(":")[0] for t in x.stdout.split()]
            if fail == 0 and x.returncode: Path(f"zz_{seed}.nl").write_text(src); return seed, "VALUE", x.stderr[:80]
            if x.returncode and "ssert" not in x.stderr and x.returncode != -4 and x.returncode != -6: return seed, "RC", str(x.returncode) + x.stderr[:200]
            if x.returncode == 0 and got != m.trace or got != m.trace[:len(got)]: Path(f"zz_{seed}.nl").write_text(src); return seed, "TRACE", f"{fail} {got} {m.trace}"
        return seed, "right", ""
    finally:
        for e in (".nl", ".c", ".x"): d.with_suffix(e).unlink(missing_ok=True)
SAN = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all"] if "--asan" in sys.argv else []
LOOP = .6
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: rows = list(ex.map(one, range(SEED, SEED + N), chunksize=8))
    print(collections.Counter(r[1] for r in rows)); print(collections.Counter((r[1], r[2].split(' ')[0][:40]) for r in rows if r[1].startswith("refused")).most_common(12))
    for r in rows:
        if r[1].isupper(): print(*r); break
    print([r[0] for r in rows if r[1] == "refused-right"][:12], [r[0] for r in rows if r[1].isupper()][:12])

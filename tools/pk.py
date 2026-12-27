"""Slip checker written only from the specification (not from any compiler).
Parses, type-checks, tracks ownership, and interprets with every precondition checked at run time."""
import re, sys
sys.setrecursionlimit(200000)
INTS = {}
for n in (8, 16, 32, 64):
    INTS[f"i{n}"] = (-(1 << (n-1)), (1 << (n-1)) - 1)
    INTS[f"u{n}"] = (0, (1 << n) - 1)
    INTS[f"m{n}"] = (0, (1 << n) - 1)
INTS["usize"] = (0, (1 << 64) - 1)
RES = {"fn","let","return","match","if","else","loop","continue","break"} | set(INTS) | {"unit","true","false","byte"}
NEVER = "never"
class E(Exception): pass
class Stop(Exception): pass

TOK = re.compile(r"\s+|(?P<n>\d+)|(?P<w>[A-Za-z_]\w*)|(?P<p>->|=>|::|==|!=|<=|>=|&&|\|\||<<|>>|[-+*/%<>=!(){}\[\],;:.@|])")
def lex(s):
    out, i, line = [], 0, 1
    while i < len(s):
        m = TOK.match(s, i)
        if not m: raise E(f"line {line}: bad character {s[i]!r}")
        if m.lastgroup: out.append((m.lastgroup, m.group(), line))
        line += m.group().count("\n"); i = m.end()
    out.append(("e", "", line)); return out

class P:
    def __init__(s, src): s.t = lex(src); s.i = 0
    @property
    def v(s): return s.t[s.i][1]
    @property
    def line(s): return s.t[s.i][2]
    def pk(s, k=1): return s.t[min(s.i+k, len(s.t)-1)][1]
    def eat(s, x):
        if s.v == x: s.i += 1; return True
        return False
    def need(s, x):
        if x == ">" and s.v in (">>", ">="):
            k, v, l = s.t[s.i]; s.t[s.i] = (k, v[1:], l); return
        if not s.eat(x): raise E(f"line {s.line}: expected {x!r}, found {s.v!r}")
    def word(s):
        k, v, l = s.t[s.i]
        if k != "w": raise E(f"line {l}: expected a name, found {v!r}")
        s.i += 1; return v
    def name(s):
        l = s.line; v = s.word()
        if v in RES: raise E(f"line {l}: reserved name {v}")
        return v
    def ty(s):
        v = s.word()
        if v in ("Array",):
            s.need("<"); t = s.ty(); s.need(","); n = int(s.t[s.i][1]); s.i += 1; s.need(">"); return ("Array", t, n)
        if v in ("HeapArray", "Option", "ptr", "slot"):
            s.need("<"); t = s.ty(); s.need(">"); return (v, t)
        if v == "Result":
            s.need("<"); a = s.ty(); s.need(","); b = s.ty(); s.need(">"); return (v, a, b)
        if v in ("ref", "span"):
            s.need("<"); m = s.word(); s.need(","); t = s.ty(); s.need(">"); return (v, m, t)
        return v
    def unit(s):
        d = dict(structs={}, sums={}, fns={}, opaque=set(), names=set())
        def reg(n):
            if n in d["names"]: raise E(f"line {s.line}: duplicate declaration {n}")
            d["names"].add(n)
        while s.v:
            exp = ext = False
            if s.v == "struct":
                s.i += 1; n = s.name(); reg(n); s.need("{"); fs = []
                while not s.eat("}"):
                    f = s.word(); s.need(":"); fs.append((f, s.ty()))
                    if not s.eat(","): s.need("}"); break
                if len({f for f, _ in fs}) != len(fs) or not fs: raise E(f"bad fields in {n}")
                d["structs"][n] = fs; continue
            if s.v == "sum":
                s.i += 1; n = s.name(); reg(n); s.need("{"); vs = []
                while not s.eat("}"):
                    f = s.word(); t = None
                    if s.eat("("): t = s.ty(); s.need(")")
                    vs.append((f, t))
                    if not s.eat(","): s.need("}"); break
                d["sums"][n] = vs; continue
            if s.v == "unchecked": s.i += 1; ext = True
            if s.v == "extern":
                s.i += 1; s.need("("); s.need("c")
                if s.eat(","):
                    while s.v != ")": s.i += 1
                s.need(")")
                if s.v == "type": s.i += 1; n = s.name(); reg(n); d["opaque"].add(n); s.need(";"); continue
            if s.v == "export": s.i += 1; s.need("("); s.need("c"); s.need(")"); exp = True
            s.need("fn"); l = s.line; n = s.name(); reg(n); s.need("("); ps = []; marks = []
            while not s.eat(")"):
                mk = []
                while s.v in ("nonnull", "cstr") and s.pk() != ":": mk.append(s.v); s.i += 1
                pn = s.name(); s.need(":"); ps.append((pn, s.ty())); marks.append(mk)
                if not s.eat(","): s.need(")"); break
            s.need("->"); r = s.ty()
            if ext: s.need(";"); b = None
            else: b = s.block()
            d["fns"][n] = dict(ps=ps, r=r, b=b, exp=exp, marks=marks, line=l)
        return d
    def block(s):
        l = s.line; s.need("{"); items = []; tail = None
        while not s.eat("}"):
            q = s.line
            if s.eat("return"): e = s.expr(); s.need(";"); items.append(("return", q, e)); continue
            if s.eat("break"): e = s.expr(); s.need(";"); items.append(("break", q, e)); continue
            if s.eat("continue"):
                s.need("("); a = []
                while not s.eat(")"):
                    a.append(s.expr())
                    if not s.eat(","): s.need(")"); break
                s.need(";"); items.append(("continue", q, a)); continue
            if s.eat("let"):
                if s.eat("("):
                    ns = [s.name()]
                    while s.eat(","): ns.append(s.name())
                    s.need(")"); s.need("="); e = s.expr(); s.need(";"); items.append(("letm", q, ns, e)); continue
                n = s.name()
                if s.eat("{"):
                    fs = []
                    while not s.eat("}"):
                        f = s.word(); b = f
                        if s.eat(":"): b = s.word()
                        if b in RES: raise E(f"line {q}: reserved name {b}")
                        fs.append((f, b))
                        if not s.eat(","): s.need("}"); break
                    s.need("="); e = s.expr(); s.need(";"); items.append(("lets", q, n, fs, e)); continue
                s.need("="); e = s.expr(); s.need(";"); items.append(("let", q, n, e)); continue
            e = s.expr()
            if s.eat(";"): items.append(("expr", q, e)); continue
            tail = e; s.need("}"); break
        return ("block", l, items, tail)
    def expr(s): return s.lor()
    def lor(s):
        a = s.land()
        while s.v == "||": l = s.line; s.i += 1; a = ("log", l, "||", a, s.land())
        return a
    def land(s):
        a = s.cmp()
        while s.v == "&&": l = s.line; s.i += 1; a = ("log", l, "&&", a, s.cmp())
        return a
    def cmp(s):
        a = s.add()
        if s.v in ("==","!=","<","<=",">",">="):
            l = s.line; o = s.v; s.i += 1; a = ("cmp", l, o, a, s.add())
            if s.v in ("==","!=","<","<=",">",">="): raise E(f"line {l}: chained comparison")
        return a
    def add(s):
        a = s.mul()
        while s.v in ("+","-"): l = s.line; o = s.v; s.i += 1; a = ("bin", l, o, a, s.mul())
        return a
    def mul(s):
        a = s.un()
        while s.v in ("*","/","%"): l = s.line; o = s.v; s.i += 1; a = ("bin", l, o, a, s.un())
        return a
    def un(s):
        l = s.line
        if s.eat("!"): return ("not", l, s.un())
        return s.prim()
    def args(s):
        a = []
        while not s.eat(")"):
            a.append(s.expr())
            if not s.eat(","): s.need(")"); break
        return a
    def prim(s):
        l = s.line; k, v, _ = s.t[s.i]
        if v == "{": return s.block()
        if k != "w": raise E(f"line {l}: unexpected {v!r}")
        if v in ("true","false"): s.i += 1; return ("bool", l, v == "true")
        if v == "unit": s.i += 1; return ("unit", l)
        if v == "if":
            s.i += 1; s.need("("); c = s.expr(); s.need(")"); a = s.block(); s.need("else"); return ("if", l, c, a, s.block())
        if v == "loop":
            s.i += 1; s.need("("); ps = []
            while not s.eat(")"):
                n = s.name(); s.need("="); ps.append((n, s.expr()))
                if not s.eat(","): s.need(")"); break
            return ("loop", l, ps, s.block())
        if v == "match":
            s.i += 1; e = s.expr(); s.need("{"); arms = []
            while not s.eat("}"):
                q = s.word(); b = None
                if s.eat("("): b = "_" if s.eat("_") else s.name(); s.need(")")
                s.need("=>"); arms.append((q, b, s.block()))
                if not s.eat(","): s.need("}"); break
            return ("match", l, e, arms)
        if v in INTS or v == "byte":
            s.i += 1; s.need("(")
            neg = s.v == "-" and s.t[s.i+1][0] == "n"
            if neg: s.i += 1
            if s.t[s.i][0] == "n" and s.pk() == ")":
                n = int(s.v); s.i += 2
                if v == "byte": raise E(f"line {l}: byte literal")
                n = -n if neg else n
                if not INTS[v][0] <= n <= INTS[v][1]: raise E(f"line {l}: literal out of range")
                return ("lit", l, v, n)
            if s.t[s.i][0] == "n": raise E(f"line {l}: bare integer")
            e = s.expr(); s.need(")"); return ("conv", l, v, e)
        if v in ("loan_read","loan_write","loan_exclusive_read","loan_read_ptr") :
            s.i += 1; s.need("("); n = s.name(); f = None
            if s.eat("@"): f = s.word()
            s.need(")"); s.need("{"); s.need("|"); b = s.name(); s.need("|")
            s.i -= 1; s.t[s.i] = ("p", "{", s.t[s.i][2]); return ("loan", l, v, n, f, b, s.block())
        if v in ("Array","Option","Result"):
            t = s.ty()
            if t[0] == "Array":
                s.need("{"); a = []
                while not s.eat("}"):
                    a.append(s.expr())
                    if not s.eat(","): s.need("}"); break
                return ("array", l, t, a)
            s.need("::"); return s.ctor(l, t)
        if v in ("try_heap_array","try_allocate_one","into_slot","erase_slot"):
            s.i += 1; s.need("<"); t = s.ty(); s.need(">"); s.need("("); return ("call", l, v, t, s.args())
        s.i += 1
        if s.v == "::": s.i += 1; return s.ctor(l, v)
        if s.v == "(":
            s.i += 1
            if v in ("ref_from_ptr",): m = s.word(); s.need(","); return ("call", l, v, m, s.args())
            return ("call", l, v, None, s.args())
        if s.v == "@": s.i += 1; f = s.word(); return ("proj", l, v, f)
        if s.v == "{" and v[0].isupper():
            s.i += 1; fs = []
            while not s.eat("}"):
                f = s.word(); s.need(":"); fs.append((f, s.expr()))
                if not s.eat(","): s.need("}"); break
            return ("struct", l, v, fs)
        if v in RES: raise E(f"line {l}: unexpected {v}")
        return ("var", l, v)
    def ctor(s, l, t):
        q = s.word(); a = None
        if s.eat("("): a = s.expr(); s.need(")")
        return ("ctor", l, t, q, a)

CORE = {"len","element","subspan","array_span","read","store","replace","swap","copy_elements","release_heap","assert","lifetime_domain","finalize_domain","initialize","destroy","take","deallocate","ptr_from_ref","storage_len","storage_read_byte","storage_write_byte","copy_raw_bytes","try_heap_array","try_allocate_one","into_slot","erase_slot","ref_from_ptr"}
ONE = [("allocation","Allocation"),("raw","Storage")]
class T:
    """Static checks: exact types, scopes, ownership."""
    def __init__(s, u): s.u = u; s.errs = []; s.uses = dict(asserts=0)
    def err(s, l, m): s.errs.append(f"line {l}: {m}")
    def fields(s, t): return ONE if t == "OneBacking" else s.u["structs"].get(t)
    def variants(s, t):
        if isinstance(t, tuple) and t[0] == "Option": return [("None", None), ("Some", t[1])]
        if isinstance(t, tuple) and t[0] == "Result": return [("Ok", t[1]), ("Err", t[2])]
        return s.u["sums"].get(t)
    def copy(s, t):
        if t in ("Allocation","Storage","LifetimeDomain","OneBacking"): return False
        if isinstance(t, tuple):
            if t[0] in ("HeapArray","slot","xref"): return False
            if t[0] in ("Array",): return s.copy(t[1])
            if t[0] in ("Option","Result"): return all(s.copy(x) for x in t[1:])
            return True
        if t in s.u["structs"]: return all(s.copy(x) for _, x in s.u["structs"][t])
        if t in s.u["sums"]: return all(x is None or s.copy(x) for _, x in s.u["sums"][t])
        return True
    def disc(s, t): return (isinstance(t, tuple) and t[0] == "xref") or s.copy(t)
    def known(s, t, l):
        if isinstance(t, tuple):
            for x in t[1:]:
                if isinstance(x, tuple) or (isinstance(x, str) and x not in ("read","write")): s.known(x, l)
        elif t not in INTS and t not in ("bool","byte","unit","Allocation","Storage","LifetimeDomain","OneBacking") and t not in s.u["structs"] and t not in s.u["sums"] and t not in s.u["opaque"]:
            s.err(l, f"unknown type {t}")
    def heapy(s, t): return isinstance(t, tuple) and t[0] == "HeapArray"
    def plain(s, t):
        if isinstance(t, tuple): return t[0] == "Array" and s.plain(t[1])
        if t in s.u["structs"]: return all(s.plain(x) for _, x in s.u["structs"][t])
        return t in INTS or t in ("bool","byte")
    def run(s):
        for n, fs in s.u["structs"].items():
            for f, t in fs:
                s.known(t, 0)
                ok = t in INTS or t in ("bool","byte","unit","Allocation","Storage","LifetimeDomain") or t in s.u["structs"] and s.copy(t) or s.heapy(t) or isinstance(t, tuple) and (t[0] == "ptr" or t[0] == "Option" and t[1] == ("ptr", n))
                if not ok: s.err(0, f"field type {n}.{f}")
                if s.heapy(t) and not s.plain(t[1]): s.err(0, f"heap element {n}.{f}")
        for n, vs in s.u["sums"].items():
            for _, t in vs:
                if t: s.known(t, 0)
        for n, f in s.u["fns"].items():
            for pn, t in f["ps"]:
                s.known(t, f["line"])
                if isinstance(t, tuple) and t[0] == "span" and not s.plain(t[2]): s.err(f["line"], "span parameter element")
                if isinstance(t, tuple) and t[0] == "ref" and s.heapy(t[2]): s.err(f["line"], "ref to HeapArray parameter")
            s.known(f["r"], f["line"])
            if isinstance(f["r"], tuple) and f["r"][0] in ("ref","span"): s.err(f["line"], "borrowed result")
            if f["b"] is None: continue
            s.fn = f; s.sc = [{}]; s.loops = []; s.barrier = 0
            for pn, t in f["ps"]: s.bind(pn, t, f["line"])
            t = s.block(f["b"], new=False)
            if t is not NEVER:
                if t != f["r"]: s.err(f["line"], f"result {t} is not {f['r']} in {n}")
        return s.errs
    def bind(s, n, t, l):
        if n in s.sc[-1]: s.err(l, f"name {n} is already bound in this scope")
        if t == NEVER: t = "unit"
        s.sc[-1][n] = dict(t=t, a=True, l=l)
    def look(s, n, l):
        for d in reversed(s.sc):
            if n in d: return d[n]
        s.err(l, f"unknown name {n}"); raise E("; ".join(s.errs))
    def snap(s): return [{n: b["a"] for n, b in d.items()} for d in s.sc]
    def rest(s, q):
        for d, e in zip(s.sc, q):
            for n in e: d[n]["a"] = e[n]
    def leave(s, d, l):
        for n, b in d.items():
            if b["a"] and not s.disc(b["t"]): s.err(l, f"{n}: responsibility left at exit (bound at line {b['l']})")
    def block(s, b, new=True, binds=()):
        if new: s.sc.append({})
        for n, t in binds: s.bind(n, t, b[1])
        dead = False
        for it in b[2]:
            k, l = it[0], it[1]
            if dead: s.err(l, "unreachable item")
            if k == "return":
                t = s.ex(it[2]);
                if s.barrier: s.err(l, "return inside loan")
                if t is not NEVER and t != s.fn["r"]: s.err(l, f"return type {t} is not {s.fn['r']}")
                for d in s.sc: s.leave(d, l)
                dead = True
            elif k == "break":
                t = s.ex(it[2]);
                if not s.loops or s.loops[-1]["bar"] != s.barrier: s.err(l, "break outside loop"); dead = True; continue
                L = s.loops[-1]
                for d in s.sc[L["depth"]:]: s.leave(d, l)
                if L["t"] not in (None, t): s.err(l, f"break type {t} is not {L['t']}")
                L["t"] = t; L["outs"].append(s.snap()[:L["depth"]]); dead = True
            elif k == "continue":
                if not s.loops or s.loops[-1]["bar"] != s.barrier: s.err(l, "continue outside loop"); dead = True; continue
                L = s.loops[-1]; ts = [s.ex(a) for a in it[2]]
                if ts != L["ps"]: s.err(l, f"continue types {ts} are not {L['ps']}")
                if s.snap()[:L["depth"]] != L["entry"]: s.err(l, "outer availability changed at continue")
                for d in s.sc[L["depth"]:]: s.leave(d, l)
                dead = True
            elif k == "let": t = s.ex(it[3]); dead |= t is NEVER; s.bind(it[2], t, l)
            elif k == "letm":
                t = s.ex(it[3])
                if not (isinstance(t, tuple) and t[0] == "multi"): s.err(l, "not a multi result")
                else:
                    for n, x in zip(it[2], t[1:]): s.bind(n, x, l)
            elif k == "lets":
                t = s.ex(it[4]); fs = s.fields(it[2])
                if t != it[2]: s.err(l, f"destructure {t} as {it[2]}")
                if sorted(f for f, _ in it[3]) != sorted(f for f, _ in fs): s.err(l, "destructure fields")
                for f, n in it[3]: s.bind(n, dict(fs)[f], l)
            else:
                t = s.ex(it[2])
                if t is NEVER: dead = True
                elif not s.disc(t): s.err(l, f"discarded {t}")
        if b[3]:
            if dead: s.err(b[3][1], "unreachable tail")
            t = s.ex(b[3])
        else: t = NEVER if dead else "unit"
        if t is not NEVER: s.leave(s.sc[-1], b[1])
        if new: s.sc.pop()
        return t
    def join(s, l, outs):
        live = [(t, q) for t, q in outs if t is not NEVER]
        if not live: return NEVER
        if any(t != live[0][0] for t, _ in live): s.err(l, f"arm types differ {[t for t, _ in live]}")
        if any(q != live[0][1] for _, q in live): s.err(l, "arm availability differs")
        s.rest(live[0][1]); return live[0][0]
    def fit(s, l, got, want, what=""):
        if got is NEVER or got == want: return
        if isinstance(got, tuple) and isinstance(want, tuple) and got[0] == want[0] and got[0] in ("ref","span") and got[1] == "write" and want[1] == "read" and got[2] == want[2]: return
        s.err(l, f"{what} expected {want}, got {got}")
    def ex(s, e):
        k, l = e[0], e[1]
        if k == "lit": return e[2]
        if k == "bool": return "bool"
        if k == "unit": return "unit"
        if k == "var":
            b = s.look(e[2], l)
            if not b["a"]: s.err(l, f"{e[2]} was already consumed")
            if not s.copy(b["t"]): b["a"] = False
            return b["t"]
        if k == "proj":
            b = s.look(e[2], l); t = b["t"]
            if not b["a"]: s.err(l, f"{e[2]} was already consumed")
            if isinstance(t, tuple) and t[0] == "ref":
                f = dict(s.fields(t[2]) or {}).get(e[3])
                if f is None: s.err(l, f"no field {e[3]} in {t}"); return "unit"
                return ("ref", t[1], f)
            f = dict(s.fields(t) or {}).get(e[3])
            if f is None: s.err(l, f"no field {e[3]} in {t}"); return "unit"
            if not s.copy(f): s.err(l, f"non-Copy field {e[3]} used by value")
            return f
        if k == "bin":
            a, b = s.ex(e[3]), s.ex(e[4])
            if a != b or a not in INTS or a[0] == "m" and e[2] in "/%": s.err(l, f"{a} {e[2]} {b}")
            return a
        if k == "cmp":
            a, b = s.ex(e[3]), s.ex(e[4])
            if a != b or a not in INTS or a[0] == "m" and e[2] not in ("==","!="): s.err(l, f"{a} {e[2]} {b}")
            return "bool"
        if k == "log":
            s.fit(l, s.ex(e[3]), "bool"); q = s.snap(); s.fit(l, s.ex(e[4]), "bool")
            if q != s.snap(): s.err(l, "availability differs after lazy operand")
            return "bool"
        if k == "not": s.fit(l, s.ex(e[2]), "bool"); return "bool"
        if k == "block": return s.block(e)
        if k == "conv":
            t = s.ex(e[3]); to = e[2]
            fixed = lambda x: x in INTS and x[0] in "iu" 
            ok = to != t and (fixed(to) and fixed(t) or {to, t} == {"byte","u8"} or to == "usize" and t in INTS or t == "usize" and to in INTS)
            if not ok: s.err(l, f"conversion {t} -> {to}")
            return to
        if k == "if":
            s.fit(l, s.ex(e[2]), "bool", "condition"); q = s.snap(); outs = []
            for b in e[3:5]: s.rest(q); t = s.block(b); outs.append((t, s.snap()))
            return s.join(l, outs)
        if k == "match":
            t = s.ex(e[2]); m = None; st = t
            if isinstance(t, tuple) and t[0] == "ref": m = t[1]; st = t[2]
            vs = s.variants(st)
            if vs is None: s.err(l, f"match on {t}"); raise E("; ".join(s.errs))
            if sorted(a[0] for a in e[3]) != sorted(v for v, _ in vs): s.err(l, f"arms do not cover {st}")
            q = s.snap(); outs = []; vs = dict(vs)
            for v, b, body in e[3]:
                s.rest(q); pt = vs.get(v)
                if (pt is None) != (b is None): s.err(l, f"payload shape of {v}")
                if b == "_" and m is None and pt and not s.disc(pt): s.err(l, "discarded payload")
                binds = [(b, ("ref", m, pt) if m else pt)] if b and b != "_" else []
                r = s.block(body, binds=binds); outs.append((r, s.snap()))
            return s.join(l, outs)
        if k == "loop":
            ps = [s.ex(x) for _, x in e[2]]
            for p in ps:
                if not s.copy(p) or isinstance(p, tuple) and p[0] in ("span","ref"): s.err(l, f"loop parameter {p}")
            L = dict(ps=ps, depth=len(s.sc), entry=s.snap(), t=None, outs=[], bar=s.barrier)
            if s.loops and s.loops[-1]["bar"] is not None: L["nested"] = True; s.uses["nested"] = s.uses.get("nested", 0) + 1
            s.loops.append(L); t = s.block(e[3], binds=[(n, p) for (n, _), p in zip(e[2], ps)]); s.loops.pop()
            if t is not NEVER: s.err(l, "loop body falls through")
            if not L["outs"]: return NEVER
            if any(o != L["outs"][0] for o in L["outs"]): s.err(l, "break availability differs")
            s.rest(L["outs"][0]); return L["t"]
        if k == "loan":
            b = s.look(e[3], l); t = b["t"]
            if not b["a"]: s.err(l, f"{e[3]} was already consumed")
            if e[4]:
                t = dict(s.fields(t) or {}).get(e[4])
                if t is None: s.err(l, "loan field"); return "unit"
            elif isinstance(t, tuple) and t[0] in ("span","ref"): s.err(l, "loan of span/ref")
            bt = ("xref", t) if e[2] == "loan_exclusive_read" else ("ref", "write" if e[2] == "loan_write" else "read", t)
            s.barrier += 1; r = s.block(e[6], binds=[(e[5], bt)]); s.barrier -= 1
            if not b["a"]: s.err(l, f"{e[3]} consumed while lent")
            if isinstance(r, tuple) and r[0] in ("ref","span"): s.err(l, "borrow leaves the loan")
            return r
        if k == "array":
            if len(e[3]) != e[2][2]: s.err(l, f"{len(e[3])} initializers for {e[2][2]}")
            for a in e[3]: s.fit(l, s.ex(a), e[2][1], "element")
            return e[2]
        if k == "struct":
            fs = s.fields(e[2])
            if fs is None: s.err(l, f"unknown struct {e[2]}"); raise E("; ".join(s.errs))
            if sorted(f for f, _ in e[3]) != sorted(f for f, _ in fs): s.err(l, f"fields of {e[2]}")
            for f, x in e[3]: s.fit(l, s.ex(x), dict(fs).get(f), f"field {f}")
            return e[2]
        if k == "ctor":
            s.known(e[2], l); vs = dict(s.variants(e[2]) or {})
            if e[3] not in vs: s.err(l, f"no variant {e[3]} in {e[2]}"); return e[2]
            if (vs[e[3]] is None) != (e[4] is None): s.err(l, f"payload of {e[3]}")
            if e[4]: s.fit(l, s.ex(e[4]), vs[e[3]], "payload")
            return e[2]
        if k == "call":
            n, ta, a = e[2:]
            f = s.u["fns"].get(n)
            if n == "assert": s.uses["asserts"] += 1; s.purity(a[0], l)
            ts = [s.ex(x) for x in a]
            if f:
                if len(ts) != len(f["ps"]): s.err(l, f"{n}: argument count")
                for (pn, want), got in zip(f["ps"], ts): s.fit(l, got, want, f"{n}.{pn}")
                return f["r"]
            if n not in CORE: s.err(l, f"unknown function {n}"); return "unit"
            return s.core(l, n, ta, ts)
        raise E(f"line {l}: {k}")
    def purity(s, e, l):
        if e[0] in ("lit","bool","var","proj"): return
        if e[0] in ("bin","cmp","log"): s.purity(e[3], l); s.purity(e[4], l); return
        if e[0] == "not": s.purity(e[2], l); return
        if e[0] == "block" and not e[2] and e[3]: s.purity(e[3], l); return
        if e[0] == "call" and e[2] == "len" and e[4][0][0] == "var": return
        s.err(l, "assert predicate")
    def core(s, l, n, ta, ts):
        def want(*w):
            if len(ts) != len(w): s.err(l, f"{n}: argument count")
            for g, x in zip(ts, w):
                if x is not None: s.fit(l, g, x, n)
        a = ts[0] if ts else None
        is_ = lambda t, k: isinstance(t, tuple) and t[0] == k
        if n == "len": 
            if not is_(a, "span"): s.err(l, f"len of {a}")
            return "usize"
        if n == "element": want(None, "usize"); return ("ref",) + a[1:] if is_(a, "span") else s.bad(l, n, a)
        if n == "subspan": want(None, "usize", "usize"); return a if is_(a, "span") else s.bad(l, n, a)
        if n == "array_span":
            if is_(a, "ref") and isinstance(a[2], tuple) and a[2][0] in ("Array","HeapArray"): return ("span", a[1], a[2][1])
            return s.bad(l, n, a)
        if n == "read":
            if not is_(a, "ref") or not s.copy(a[2]): return s.bad(l, n, a)
            return a[2]
        if n in ("store","replace"):
            if not is_(a, "ref") or a[1] != "write" or not s.copy(a[2]) and not (n == "replace"): return s.bad(l, n, a)
            want(None, a[2]); return "unit" if n == "store" else a[2]
        if n == "swap":
            if not is_(a, "ref") or a[1] != "write" or ts[1] != a: return s.bad(l, n, ts)
            return "unit"
        if n == "copy_elements":
            if not is_(a, "span") or a[1] != "write": return s.bad(l, n, a)
            want(None, ("span", "read", a[2])); return "unit"
        if n == "release_heap": return "unit" if is_(a, "HeapArray") else s.bad(l, n, a)
        if n == "assert": want("bool"); return "unit"
        if n == "try_heap_array":
            want("usize")
            if not s.plain(ta): s.err(l, "heap element type")
            return ("Option", ("HeapArray", ta))
        if n == "try_allocate_one": want(); return ("Option", "OneBacking")
        if n == "into_slot": want("Storage"); return ("slot", ta)
        if n == "erase_slot": want(("slot", ta)); return "Storage"
        if n == "lifetime_domain": want(); return "LifetimeDomain"
        if n == "finalize_domain": want("LifetimeDomain"); return "unit"
        if n == "initialize": want(None, a[1], ("ref","read","LifetimeDomain")); return ("ptr", a[1])
        if n == "destroy": want(None, ("xref","LifetimeDomain")); return ("slot", a[1])
        if n == "take": want(None, ("xref","LifetimeDomain")); return ("multi", a[1], ("slot", a[1]))
        if n == "deallocate": want("Allocation","Storage"); return "unit"
        if n == "ref_from_ptr": want(None, ("ref","read","LifetimeDomain")); return ("ref", ta, a[1])
        R = ("ref","read","Storage")
        if n == "storage_len": want(R); return "usize"
        if n == "storage_read_byte": want(R, "usize"); return "byte"
        if n == "storage_write_byte": want(R, "usize", "byte"); return "unit"
        if n == "copy_raw_bytes": want(R, "usize", R, "usize", "usize"); return "unit"
        s.err(l, f"core {n}"); return "unit"
    def bad(s, l, n, a): s.err(l, f"{n} on {a}"); return "unit"

# ---- interpreter
class Fault(Exception): pass
class Ret(Exception):
    def __init__(s, v): s.v = v
class Brk(Ret): pass
class Cont(Ret): pass
class St:
    __slots__ = ("n","f")
    def __init__(s, n, f): s.n = n; s.f = f
class Sm:
    __slots__ = ("v","p")
    def __init__(s, v, p): s.v = v; s.p = p
class Hp:
    def __init__(s, d): s.d = d; s.dead = False
class Ref:
    __slots__ = ("c","k","h")
    def __init__(s, c, k, h=None): s.c = c; s.k = k; s.h = h
    def get(s):
        if s.h and s.h.dead: raise Fault("use after release")
        return s.c[s.k]
    def put(s, v):
        if s.h and s.h.dead: raise Fault("use after release")
        s.c[s.k] = v
class Sp:
    __slots__ = ("d","o","n","h")
    def __init__(s, d, o, n, h): s.d = d; s.o = o; s.n = n; s.h = h
class Raw:
    def __init__(s, n): s.b = [None]*n; s.dead = False
def cp(v):
    if isinstance(v, St): return St(v.n, {k: cp(x) for k, x in v.f.items()})
    if isinstance(v, Sm): return Sm(v.v, [cp(v.p[0])])
    if isinstance(v, list): return [cp(x) for x in v]
    return v
class I:
    def __init__(s, u, limit=20_000_000, ext=None):
        s.u = u; s.steps = 0; s.limit = limit; s.allocs = s.frees = 0; s.ext = ext or {}; s.live = set(); s.where = 0
    def zero(s, t):
        if t in INTS or t == "byte": return 0
        if t == "bool": return False
        if isinstance(t, tuple): return [s.zero(t[1]) for _ in range(t[2])]
        return St(t, {f: s.zero(x) for f, x in s.u["structs"][t]})
    def call(s, n, args):
        f = s.u["fns"][n]
        if f["b"] is None: return s.ext[n](*args)
        env = [{p: [a] for (p, _), a in zip(f["ps"], args)}]
        try: return s.block(f["b"], env)
        except Ret as r:
            if type(r) is Ret: return r.v
            raise
    def fault(s, l, m): raise Fault(f"line {l}: {m}")
    def rng(s, l, t, v):
        if t[0] == "m": return v & INTS[t][1]
        if not INTS[t][0] <= v <= INTS[t][1]: s.fault(l, f"overflow in {t}: {v}")
        return v
    def block(s, b, env, binds=None):
        env = env + [binds or {}]; top = env[-1]
        for it in b[2]:
            k, l = it[0], it[1]; s.steps += 1
            if s.steps > s.limit: raise Stop("step limit")
            if k == "let": top[it[2]] = [s.ex(it[3], env)]
            elif k == "expr": s.ex(it[2], env)
            elif k == "return": raise Ret(s.ex(it[2], env))
            elif k == "break": raise Brk(s.ex(it[2], env))
            elif k == "continue": raise Cont([s.ex(a, env) for a in it[2]])
            elif k == "lets":
                v = s.ex(it[4], env)
                for f, n in it[3]: top[n] = [v.f[f]]
            elif k == "letm":
                for n, x in zip(it[2], s.ex(it[3], env)): top[n] = [x]
        return s.ex(b[3], env) if b[3] else None
    def cell(s, n, env):
        for d in reversed(env):
            if n in d: return d[n]
        raise Fault("name " + n)
    def ty(s, e): return s.types[id(e)]
    def ex(s, e, env):
        k, l = e[0], e[1]
        if k == "lit": return e[3]
        if k == "var": return cp(s.cell(e[2], env)[0])
        if k == "bool": return e[2]
        if k == "unit": return None
        if k == "proj":
            v = s.cell(e[2], env)[0]
            if isinstance(v, Ref): return Ref(v.get().f, e[3], v.h)
            return cp(v.f[e[3]])
        if k == "bin":
            a = s.ex(e[3], env); b = s.ex(e[4], env); o = e[2]; t = e[5]
            if o == "+": r = a + b
            elif o == "-": r = a - b
            elif o == "*": r = a * b
            else:
                if b == 0: s.fault(l, "division by zero")
                q = abs(a) // abs(b); q = q if (a < 0) == (b < 0) else -q
                if o == "/": r = q
                else: return a - q*b
            return s.rng(l, t, r)
        if k == "cmp":
            a = s.ex(e[3], env); b = s.ex(e[4], env)
            return {"==": a == b, "!=": a != b, "<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[e[2]]
        if k == "log":
            a = s.ex(e[3], env)
            if e[2] == "&&": return s.ex(e[4], env) if a else False
            return True if a else s.ex(e[4], env)
        if k == "not": return not s.ex(e[2], env)
        if k == "block": return s.block(e, env)
        if k == "conv":
            v = s.ex(e[3], env)
            if e[2] == "byte": return v
            if not INTS[e[2]][0] <= v <= INTS[e[2]][1]: s.fault(l, f"conversion to {e[2]}: {v}")
            return v
        if k == "if": return s.block(e[3] if s.ex(e[2], env) else e[4], env)
        if k == "match":
            v = s.ex(e[2], env); r = None
            if isinstance(v, Ref): r = v; v = v.get()
            for q, b, body in e[3]:
                if q == v.v:
                    pay = (Ref(v.p, 0, r.h) if r else v.p[0]) if b and b != "_" else None
                    return s.block(body, env, {b: [pay]} if b and b != "_" else None)
        if k == "loop":
            vals = [s.ex(x, env) for _, x in e[2]]
            while True:
                s.steps += 1
                if s.steps > s.limit: raise Stop("step limit")
                try: s.block(e[3], env, {n: [v] for (n, _), v in zip(e[2], vals)})
                except Cont as c: vals = c.v
                except Brk as b: return b.v
        if k == "loan":
            c = s.cell(e[3], env)
            r = Ref(c[0].f, e[4]) if e[4] else Ref(c, 0)
            return s.block(e[6], env, {e[5]: [r]})
        if k == "array": return [s.ex(a, env) for a in e[3]]
        if k == "struct": return St(e[2], {f: s.ex(x, env) for f, x in e[3]})
        if k == "ctor": return Sm(e[3], [s.ex(e[4], env) if e[4] else None])
        if k == "call":
            a = [s.ex(x, env) for x in e[4]]
            if e[2] in s.u["fns"]: return s.call(e[2], a)
            return s.core(l, e[2], e[3], a)
    def core(s, l, n, ta, a):
        if n == "len": return a[0].n
        if n == "element":
            if not a[1] < a[0].n: s.fault(l, f"index {a[1]} of {a[0].n}")
            return Ref(a[0].d, a[0].o + a[1], a[0].h)
        if n == "subspan":
            if a[1] > a[0].n or a[2] > a[0].n - a[1]: s.fault(l, f"subspan {a[1]},{a[2]} of {a[0].n}")
            return Sp(a[0].d, a[0].o + a[1], a[2], a[0].h)
        if n == "array_span":
            v = a[0].get()
            if isinstance(v, Hp):
                if v.dead: s.fault(l, "use after release")
                return Sp(v.d, 0, len(v.d), v)
            return Sp(v, 0, len(v), a[0].h)
        try:
            if n == "read": return cp(a[0].get())
            if n == "store": a[0].put(a[1]); return None
            if n == "replace": o = a[0].get(); a[0].put(a[1]); return o
            if n == "swap": x, y = a[0].get(), a[1].get(); a[0].put(y); a[1].put(x); return None
        except Fault as f: s.fault(l, str(f))
        if n == "copy_elements":
            if a[0].n != a[1].n: s.fault(l, f"copy length {a[0].n} != {a[1].n}")
            if any(x.h and x.h.dead for x in a): s.fault(l, "use after release")
            a[0].d[a[0].o:a[0].o+a[0].n] = [cp(x) for x in a[1].d[a[1].o:a[1].o+a[1].n]]; return None
        if n == "assert":
            if not a[0]: s.fault(l, "assert false")
            return None
        if n == "try_heap_array":
            if a[0] > 50_000_000: return Sm("None", [None])
            h = Hp([s.zero(ta) for _ in range(a[0])]); s.live.add(h)
            if a[0]: s.allocs += 1
            return Sm("Some", [h])
        if n == "release_heap":
            if a[0].dead: s.fault(l, "double release")
            a[0].dead = True; s.live.discard(a[0]); s.frees += bool(a[0].d); return None
        if n == "try_allocate_one":
            s.allocs += 1; r = Raw(s.size(ta)); s.live.add(r); return Sm("Some", [St("OneBacking", {"allocation": r, "raw": r})])
        if n in ("into_slot","erase_slot"): return a[0]
        if n == "lifetime_domain": return object()
        if n == "finalize_domain": return None
        if n == "initialize": a[0].obj = [a[1]]; a[0].alive = True; return a[0]
        if n in ("destroy","take"):
            if not getattr(a[0], "alive", False): s.fault(l, "root is not live")
            a[0].alive = False; return a[0] if n == "destroy" else (a[0].obj[0], a[0])
        if n == "ref_from_ptr":
            if not getattr(a[0], "alive", False): s.fault(l, "root is not live")
            return Ref(a[0].obj, 0)
        if n == "deallocate":
            if a[0] is not a[1] or a[0].dead or getattr(a[0], "alive", False): s.fault(l, "bad deallocate")
            a[0].dead = True; s.live.discard(a[0]); s.frees += 1; return None
        r = a[0].get()
        if n == "storage_len": return len(r.b)
        if n == "storage_write_byte":
            if a[1] >= len(r.b): s.fault(l, "raw write range")
            r.b[a[1]] = a[2]; return None
        if n == "storage_read_byte":
            if a[1] >= len(r.b) or r.b[a[1]] is None: s.fault(l, "raw read")
            return r.b[a[1]]
        if n == "copy_raw_bytes":
            q = a[2].get()
            if a[1] + a[4] > len(r.b) or a[3] + a[4] > len(q.b): s.fault(l, "raw copy range")
            r.b[a[1]:a[1]+a[4]] = q.b[a[3]:a[3]+a[4]]; return None
        s.fault(l, n)
    def size(s, t):
        if isinstance(t, tuple) and t[0] == "Array": return t[2]
        return 8

def annotate(u):
    """Type every node once; bin nodes get their operand type appended."""
    t = T(u); marks = {}
    old = t.ex
    def ex(e):
        r = old(e)
        if e[0] == "bin": marks[id(e)] = r
        return r
    t.ex = ex; errs = t.run()
    def walk(e):
        if isinstance(e, tuple):
            x = tuple(walk(c) for c in e)
            return x + (marks[id(e)],) if e and e[0] == "bin" and id(e) in marks else x
        if isinstance(e, list): return [walk(c) for c in e]
        return e
    if not errs:
        for f in u["fns"].values():
            if f["b"]: f["b"] = walk(f["b"])
    return errs, t.uses
def load(path):
    u = P(open(path).read()).unit(); errs, uses = annotate(u); return u, errs, uses

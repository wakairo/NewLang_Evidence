#!/usr/bin/env python3
"""Tries the rows of asserts against what the programs really do. usage: runs.py NEWLANGC OUTDIR SEED PROGRAMS EDITS
It makes programs from a tree, runs that tree itself, for all inputs that C may give and for calls one after the other, and looks which
assert fails. A row must not continue if no run of the old version fails there and one of the new version does. Under assume, every old
assert has to hold, and only the first one that fails in a run counts. Nothing of the tool is used to find the answer."""
import collections, copy, os, random, sys
import assurance as A
cc, out, seed, programs, edits = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); os.makedirs(out, exist_ok=True); R = random.Random(seed)
Count = [0]
NAMES = ["low", "mid", "half", "pick", "last"]
class Fail(Exception): pass
# expressions: ("v", name) ("n", k) ("op", o, e, k) ("sub", k, e) ("if", a, o, b, e, e) ("call", f, [e]) ("get",) ("block", [statement], e) ("loop", e, k, e)
# statements: ("let", x, e) ("assert", e, o, k) ("put", e) ("do", e) ("box", x, e, e)
def expr(V, F, d):
    p = R.random()
    if d <= 0 or p < .25: return ("v", R.choice(V)) if V and R.random() < .85 else ("n", R.randrange(12))
    if p < .45: return ("op", R.choice("%/"), expr(V, F, d - 1), R.choice([2, 3, 4, 5, 8]))
    if p < .5: k = R.choice([4, 7, 9]); return ("sub", k, ("op", "%", expr(V, F, d - 1), k))
    if p < .65: return ("if", expr(V, F, d - 2), R.choice(["<", ">=", "=="]), ("n", R.randrange(10)), expr(V, F, d - 1), expr(V, F, d - 1))
    if p < .9 and F: f = R.choice(sorted(F)); return ("call", f, [expr(V, F, d - 2) for _ in F[f]])
    if p < .93: return ("get",)
    if p < .97: return ("loop", expr(V, F, d - 2), R.choice([3, 5]), ("v", "i") if R.random() < .5 else expr(V, F, 0))
    return block(V, F, d - 1)
def block(V, F, d):
    V = list(V); S = []
    for _ in range(R.choice([0, 1, 1, 2, 3])):
        p = R.random(); x = R.choice([x for x in "abcdpqrstuvw" if x not in V])
        if p < .45: S.append(("let", x, expr(V, F, d))); V.append(x)
        elif p < .75 and V: S.append(("assert", ("v", R.choice(V)), R.choice(["<", "<", "!="]), R.choice([2, 4, 5, 8, 9])))
        elif p < .83: S.append(("put", expr(V, F, 1)))
        elif p < .92 and F: S.append(("do", expr(V, F, d)))
        else: S.append(("box", x, expr(V, F, 1), expr(V, F, 1))); V.append(x)
    return ("block", S, expr(V, F, d))
def program():
    P = collections.OrderedDict()
    for n in NAMES[:R.choice([2, 3, 4, 5])]: q = R.choice([["x"], ["x", "y"], ["m", "k"]]); P[n] = [q, block(q, {m: P[m][0] for m in P}, 2), False]
    for n in ("go", "also")[:R.choice([1, 2])]: P[n] = [["x", "n"], block(["x", "n"], {m: P[m][0] for m in P if not P[m][2]}, 2), True]
    return P
def text(e):
    k = e[0]
    if k == "v": return e[1]
    if k == "n": return f"u8({e[1]})"
    if k == "op": return f"{{ {text(e[2])} {e[1]} u8({e[3]}) }}"
    if k == "sub": return f"{{ u8({e[1]}) - {text(e[2])} }}"
    if k == "if": return f"{{ if ({text(e[1])} {e[2]} {text(e[3])}) {{ {text(e[4])} }} else {{ {text(e[5])} }} }}"
    if k == "call": return f"{e[1]}({', '.join(map(text, e[2]))})"
    if k == "get": return "get()"
    if k == "loop": return f"{{ let top = {text(e[1])} % u8({e[2]}); loop (i = u8(0)) {{ if (i < top) {{ continue(i + u8(1)); }} else {{ break {text(e[3])}; }} }} }}"
    return "{ " + "".join(said(s) + " " for s in e[1]) + text(e[2]) + " }"
def said(s):
    if s[0] == "let": return f"let {s[1]} = {text(s[2])};"
    if s[0] == "assert": return f"assert({text(s[1])} {s[2]} u8({s[3]}));"
    if s[0] == "put": return f"put({text(s[1])});"
    if s[0] == "do": Count[0] += 1; return f"let done{Count[0]} = {text(s[1])};"
    return f"let {s[1]} = {text(s[2])}; loan_write({s[1]}) {{ |slot| store(slot, {text(s[3])}) }};"
def source(P): Count[0] = 0; return "unchecked extern(c) fn put(n: u8) -> unit;\nunchecked extern(c) fn get() -> u8;\n" + "".join(f"{'export(c) ' if c else ''}fn {n}({', '.join(x + ': u8' for x in q)}) -> u8 {text(b)}\n" for n, (q, b, c) in P.items())
def holds(a, o, b): return {"<": a < b, ">=": a >= b, "==": a == b, "!=": a != b}[o]
def asserts(P, n):
    """The asserts of n by their place in the text."""
    out = []
    def go(x):
        if isinstance(x, tuple) and x and x[0] == "assert": go(x[1]); out.append(x)     # inside first, but no assert stands in a condition's value twice
        elif isinstance(x, (tuple, list)): [go(y) for y in x]
    go(P[n][1]); return out
def run(P, calls, stop):
    """The assert that fails, as (function, which object), or None."""
    C = {"kept": 0, "fuel": 4000}
    def ev(e, E, f):
        C["fuel"] -= 1
        if C["fuel"] < 0: raise RecursionError
        k = e[0]
        if k == "v": return E[e[1]]
        if k == "n": return e[1]
        if k == "op": v = ev(e[2], E, f); return v % e[3] if e[1] == "%" else v // e[3]
        if k == "sub": return e[1] - ev(e[2], E, f)
        if k == "if": return ev(e[4] if holds(ev(e[1], E, f), e[2], ev(e[3], E, f)) else e[5], E, f)
        if k == "call": a = [ev(x, E, f) for x in e[2]]; return ev(P[e[1]][1], dict(zip(P[e[1]][0], a)), e[1])
        if k == "get": return C["kept"]
        if k == "loop": t = ev(e[1], E, f) % e[2]; return ev(e[3], {**E, "top": t, "i": t}, f)
        E = dict(E)
        for s in e[1]:
            if s[0] == "let": E[s[1]] = ev(s[2], E, f)
            elif s[0] == "assert":
                if not holds(ev(s[1], E, f), s[2], s[3]): raise Fail(f, id(s))
            elif s[0] == "put": C["kept"] = ev(s[1], E, f)
            elif s[0] == "do": ev(s[1], E, f)
            else: E[s[1]] = ev(s[2], E, f); E[s[1]] = ev(s[3], E, f)
        return ev(e[2], E, f)
    for n, a in calls:
        try: ev(P[n][1], dict(zip(P[n][0], a)), n)
        except Fail as x: return x.args
    return None
def fails(P, given):
    """{(function, which assert)} that fail in some run."""
    bad = set()
    for calls in given:
        r = run(P, calls, None)
        if r: bad.add((r[0], next(i for i, s in enumerate(asserts(P, r[0])) if id(s) == r[1])))
    return bad
def places(x, at=()):
    """All expressions and statements in a tree."""
    if isinstance(x, tuple) and x and isinstance(x[0], str): yield at, x
    if isinstance(x, (tuple, list)):
        for i, y in enumerate(x): yield from places(y, at + (i,))
def put_at(x, at, y):
    if not at: return y
    z = list(x); z[at[0]] = put_at(z[at[0]], at[1:], y); return type(x)(z)
def edit(P):
    P = collections.OrderedDict((n, list(v)) for n, v in P.items()); n = R.choice(list(P)); q, b, c = P[n]; what = R.choice(["value", "constant", "callee", "statement gone", "statement new", "order", "parameters", "assert other", "same again"])
    L = list(places(b)); before = {m: P[m][0] for m in list(P)[:list(P).index(n)] if not P[m][2]}; pick = lambda *k: R.choice([x for x in L if x[1][0] in k] or [None])
    if what in ("value", "same again"):
        x = pick("v", "n", "op", "call", "if", "get")
        if not x or x[0] and False: return None
        scope = list(q); y = x[1] if what == "same again" else expr(scope, before, 1); new = ("block", [("let", "zz", y)], ("v", "zz")) if what == "same again" else y
        b = put_at(b, x[0], new)
    elif what == "constant":
        x = pick("n", "op")
        if not x: return None
        b = put_at(b, x[0], ("n", R.randrange(12)) if x[1][0] == "n" else x[1][:3] + (R.choice([2, 3, 4, 5, 8]),))
    elif what == "callee":
        x = pick("call")
        if not x: return None
        m = [f for f in before if len(before[f]) == len(x[1][2]) and f != x[1][1]]
        if not m: return None
        b = put_at(b, x[0], ("call", R.choice(m), x[1][2]))
    elif what in ("statement gone", "statement new", "order", "assert other"):
        x = pick("block"); S = list(x[1][1]) if x else []
        if what == "statement new": S.insert(R.randrange(len(S) + 1), R.choice([("put", expr(q, before, 1)), ("do", expr(q, before, 2)), ("assert", ("v", R.choice(q)), "<", R.choice([4, 8, 9]))]))
        elif not S: return None
        elif what == "statement gone": S.pop(R.randrange(len(S)))
        elif what == "order": R.shuffle(S)
        else:
            i = [i for i, s in enumerate(S) if s[0] == "assert"]
            if not i: return None
            i = R.choice(i); S[i] = S[i][:3] + (R.choice([2, 4, 5, 8, 9]),)
        b = put_at(b, x[0], ("block", S, x[1][2]))
    elif len(q) == 2: q = q[::-1]
    else: return None
    P[n] = [q, b, c]; return what, n, P
def fresh(x):
    """Every assert an object of its own, so that a run can name it."""
    if isinstance(x, tuple): return tuple([fresh(y) for y in x])
    return [fresh(y) for y in x] if isinstance(x, list) else x
def main():
    total = collections.Counter(); false = []; H = f"{out}/promise.h"; open(H, "w").write("get: what the last put was given\n"); VALUES = [0, 1, 2, 3, 4, 5, 7, 8, 9, 12, 20, 255]
    while total["programs"] < programs:
        P = program(); mode = R.choice(["check", "assume"]); same = R.random() < .3
        for n in P: P[n][1] = fresh(P[n][1])
        ways = [(n, (x, x if same else y)) for n in P if P[n][2] for x in VALUES for y in VALUES]; given = [[w] for w in ways] + [[R.choice(ways) for _ in range(3)] for _ in range(300)]
        p = f"{out}/old.nl"; open(p, "w").write(source(P)); O = A.record(cc, p, mode, [H])
        if not O["accepted"]: total["refused programs"] += 1; total["why " + (O["refused"] or [""])[0][-90:]] += 1; continue
        try: old = fails(P, given)
        except RecursionError: continue
        total["programs"] += 1
        if mode == "assume" and old: total["assume, but an old assert fails"] += 1; continue
        for _ in range(edits):
            e = edit(P)
            if not e: continue
            what, g, Q = e
            for n in Q: Q[n][1] = fresh(Q[n][1])
            q = f"{out}/new.nl"; open(q, "w").write(source(Q)); N = A.record(cc, q, mode, [H])
            if not N["accepted"]: total["refused edits"] += 1; continue
            try: new = fails(Q, given)
            except RecursionError: continue
            D = A.diff(O, N); total["edits"] += 1; total["edit " + what] += 1; nth = collections.Counter()
            for r in sorted((r for r in D["rows"] if r["operation"] == "assert"), key=lambda r: r["index"]):
                k = (r["function"], nth[r["function"]]); nth[r["function"]] += 1; total["rows"] += 1; total[r["after"]] += 1
                if k in new and k not in old:
                    total["rows that must not continue"] += 1
                    if r["after"] == "continues": false.append((mode, what, g, r["id"])); open(f"{out}/false-{len(false)}-old.nl", "w").write(source(P)); open(f"{out}/false-{len(false)}-new.nl", "w").write(source(Q))
                elif r["function"] != g: total["others, may continue"] += 1; total["others, continue"] += r["after"] == "continues"
    print(dict(sorted(total.items()))); print("FALSE CONTINUES", len(false)); [print("  ", *x) for x in false[:12]]
if __name__ == "__main__": main()

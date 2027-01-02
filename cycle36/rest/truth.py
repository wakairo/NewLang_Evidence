#!/usr/bin/env python3
"""Runs what remaining.py tells. usage: truth.py NEWLANGC SEED PROGRAMS [x] [-w]
Makes random refused programs, puts the missing conditions in as asserts, and looks in many runs whether what was told is so:
  a fact     where the condition is asked and once more where the operation itself is done, after both of its operands
  an arm     that is told to have the condition: it must hold whenever the value came from this arm
  a caller   that is told to have the condition already: it must hold in every call from there (each call hands down its own number)
With x a wrong fact is added and every caller is told to have the condition, which both must be found. -w tells of the refusals that were not followed."""
import importlib.util, os, random, re, subprocess, sys, tempfile
_s = importlib.util.spec_from_file_location("remaining", os.environ.get("REMAINING") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "remaining.py")); M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
cc, seed, count = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed); d = tempfile.mkdtemp(); OWN = "x" in sys.argv[4:]
T = dict(programs=0, accepted=0, other=0, late=0, notrun=0, run=0, facts=0, inplace=0, callers=0, had=0, arms=0, armok=0, FACTS=0, ARMS=0, CALLERS=0); site = 0
op = lambda l, o, r: f"//L\n{l} {o} {r} //E\n"                       # the tool does not see remarks; they tell where an operation begins and ends
def atom(V): return R.choice([R.choice(V), R.choice(V), f"u8({R.randrange(1, 40)})", "read(n)", f"low({R.choice(V)})", f"bump(n, {R.choice(V)})"])
def pair(V, o):
    """An operation with one operand of any kind and one that is a name or a number, as it is mostly written."""
    x = atom(V); y = f"u8({R.randrange(1, 40)})"; y = y if "(" in x or R.random() < .5 else R.choice(V); return op(*((x, o, y) if R.random() < .6 else (y, o, x)))
def call(V):
    global site; site += 1; return f"{R.choice(['plus', 'less', 'late'])}({atom(V)}, {atom(V)}, n, u8({site}))"
def expr(V):
    x = R.random()
    if x < .2: return atom(V)
    if x < .35: return op(R.choice(V), R.choice("%/"), f"u8({R.randrange(2, 30)})")
    if x < .55: return call(V)
    if x < .58: return op("{ " + op(atom(V), R.choice("+-"), atom(V)) + "}", R.choice("+-"), atom(V))
    if x < .72: return f"two(bump(n, {atom(V)}), {op('read(n)', R.choice('+-*'), 'u8(%d)' % R.randrange(1, 40))})"      # written in between: to be asked in place
    if x < .8: return f"two({atom(V)}, {pair(V, R.choice('+-*'))})"
    return pair(V, R.choice("++-*"))
def cond(V): c = f"{R.choice(V)} {R.choice(['<', '<=', '>', '!='])} {R.choice([R.choice(V), 'u8(%d)' % R.randrange(1, 200)])}"; return c if R.random() < .7 else f"{c} && {call(V)} > u8(3)"
def again(V):
    """A name that is there already, given to another value in a block of its own; most often the sum of it and the last value."""
    o = R.choice(V); e = lambda: op(o, R.choice("+-*"), V[-1]) if R.random() < .6 else expr(V); x = R.random()
    if x < .35: return f"{{ let {o} = {atom(V)}; {e()} }}"
    if x < .6: return f"{{ let S {{ k: {o} }} = S {{ k: {atom(V)} }}; {e()} }}"
    return f"match maybe({atom(V)}, {atom(V)}) {{ None => {{ {expr(V)} }}, Some({o}) => {{ {e()} }}, }}"
def block(V, k):
    V = list(V); S = ""
    for _ in range(R.randrange(1, 4)):
        v = f"v{R.randrange(10**6)}"; x = R.random()
        if x < .25: S += f"store(n, {R.choice([atom(V), expr(V)])}); "; continue
        if x < .55: S += f"let {v} = {expr(V)}; "
        elif x < .8: S += "let {} = if ({}) {{ {} }} else {{ {} }}; ".format(v, cond(V), *(f"u8({R.randrange(1, 150)})" if R.random() < .5 else expr(V) for _ in "ab"))
        elif x < .9: S += f"let {v} = {again(V)}; "
        else: i, j = f"i{v}", f"j{v}"; S += f"let {v} = loop ({i} = u8(0), {j} = {R.choice(V)}) {{ if ({i} < u8({R.randrange(1, 9)})) {{ continue({i} + u8(1), {expr(V + [i, j, j])}); }} else {{ break {j}; }} }}; "
        V.append(v)
    if k and R.random() < .5: return S + f"if ({cond(V)}) {{ {block(V, k - 1)} }} else {{ {expr(V)} }}"
    return S + (again(V) if R.random() < .3 else expr(V))
def inner(l, o, r):
    """The body of a function, now and then with another value under the name of its first parameter."""
    x = R.random(); b = op(l, o, r)
    return b if x < .6 else f"{{ let S {{ k: p }} = S {{ k: q }}; {b} }}" if x < .8 else f"match maybe(p, q) {{ None => {{ q }}, Some(p) => {{ {b} }}, }}"
MAIN = '''#include <stdio.h>
#include <signal.h>
#include <setjmp.h>
#include "lib.h"
static unsigned char cur[32]; static int armlies; void arm(unsigned char f, unsigned char k) { cur[f] = k; } void miss(unsigned char f) { armlies += cur[f]; }
static sigjmp_buf j; static int lies, stops, failed[256]; void mark(void) { lies++; } void bad(unsigned char s) { failed[s]++; }
static void h(int s) { (void)s; siglongjmp(j, 1); }
int main(void) { signal(SIGABRT, h); signal(SIGILL, h); signal(SIGTRAP, h); for (volatile int a = 0; a < 256; a += 5) for (volatile int b = 0; b < 256; b += 5) { unsigned char n = (unsigned char)(a * 7 + b); if (sigsetjmp(j, 1)) stops++; else go((unsigned char)a, (unsigned char)b, &n); } printf("%d %d %d", lies, stops, armlies); for (int i = 0; i < 256; i++) if (failed[i]) printf(" %d", i); return 0; }
'''
for _ in range(count):
    site = 0; c = lambda x, y: R.choice([x, y, f"u8({R.randrange(1, 99)})"])
    t = "struct S { k: u8 }\nfn maybe(a: u8, b: u8) -> Option<u8> { if (a < b) { Option<u8>::Some(a) } else { Option<u8>::None } }\n" + f"fn low(x: u8) -> u8 {{ x % u8({R.randrange(2, 40)}) }}\nfn bump(n: ref<write,u8>, x: u8) -> u8 {{ store(n, x); x % u8(5) }}\nfn two(a: u8, b: u8) -> u8 {{ b }}\n" + "".join(f"fn {f}(p: u8, q: u8, n: ref<write,u8>, site: u8) -> u8 {{ {b} }}\n" for f, b in (("plus", inner("p", R.choice("+*"), c("q", "q"))), ("less", op(c("p", "u8(99)"), "-", "q")), ("late", "store(n, p); " + op("q", "+", R.choice(["read(n)", "p"]))))) + f"export(c) fn go(a: u8, b: u8, nonnull n: ref<write,u8>) -> u8 {{ {block(['a', 'b'], R.randrange(3))} }}\n"
    T["programs"] += 1; s = M.Source(cc, t, "check")
    if s.check([]) is None: T["accepted"] += 1; continue
    F = []
    try: last = M.find(s, F); told = [] if last else [(M.known(s, F, f), M.breaks(s, F, f)) for f in F]
    except M.Late: T["late"] += 1; continue
    if last: T["other"] += 1; "-w" in sys.argv and print(last[3:7], s.at(last[0]), last[8], "\n", s.made([e for f in F for e in f["edits"]])[0]); continue
    before, after, had = [], [], {}; given = [e for f in F for e in f["edits"]]; check = lambda c, no="mark()": f"if ({c}) {{ unit }} else {{ {no} }}; "
    for f, (K, b) in zip(F, told):
        K = K + ["a < u8(200)"] * (OWN and f["function"] == "go"); T["facts"] += len(K); T["inplace"] += f["inplace"]; C = " && ".join(M.said(f, a) for a in f["asserts"]); look = "".join(check(k) for k in K)
        if f["function"] in ("plus", "less", "late"):
            look = check(C, "bad(site)") + look
            for g, at, ok in b.get("callers", []):
                byte = s.lines[int(at.split(":")[0]) - 1] + int(at.split(":")[1]) - 1; i = next(i for i, x in enumerate(s.w) if x[0] == byte); k = int(re.search(r"(\d+)\)$", M.text_of(s, i, s.close[i + 1]))[1]); T["callers"] += 1; T["had"] += ok is True
                if ok or OWN: had.setdefault(k, []).append(f)
        if b.get("arms"):
            m = F.index(f); look = (check(b["need"], f"miss(u8({m}))") if b["need"] else "") + look
            for at, _, ok in b["arms"]:
                byte = s.lines[int(at.split(":")[0]) - 1] + int(at.split(":")[1]) - 1; T["arms"] += 1; T["armok"] += ok is True; before.append((byte + 1, byte + 1, f"arm(u8({m}), u8({int(ok is True or OWN)})); "))
        names = {k.split("_", 1)[1]: (k, v) for k, v in f["swap"].items()} if f["inplace"] else {}
        if names:
            z = f["edits"][0]; k = z[2].index("assert("); q = re.sub(r"\bpart\b", names["part"][0], look); given[next(i for i, x in enumerate(given) if x is z)] = (z[0], z[1], z[2][:k] + q + z[2][k:])
        else: before.append((f["where"], f["where"], look))
        o = f["byte"]; depth = 1; l = o
        while depth: l -= 1; depth += (t.startswith("//E", l)) - (t.startswith("//L", l))
        depth = 1; r = o
        while depth: r += 1; depth += (t.startswith("//L", r)) - (t.startswith("//E", r))
        q = "".join(check(k) for k in K)
        if names: q = re.sub(r"\bpart\b", "yl" if t[l + 4:o].strip() == names["part"][1] else "yr", q)
        after += [(l + 4, l + 4, "{ let yl = "), (o, o + len(f["operation"]), "; let yr = "), (r, r, f"; {q}yl {f['operation']} yr }}")]
    text = "unchecked extern(c) fn mark() -> unit;\nunchecked extern(c) fn bad(site: u8) -> unit;\nunchecked extern(c) fn arm(f: u8, k: u8) -> unit;\nunchecked extern(c) fn miss(f: u8) -> unit;\n"
    text += s.made(before + given + after)[0]; p = f"{d}/a.nl"; open(p, "w").write(text); open(f"{d}/x.h", "w").write("void mark(void);\nvoid bad(unsigned char site);\nvoid arm(unsigned char f, unsigned char k);\nvoid miss(unsigned char f);\n")
    r = subprocess.run([cc, "--emit-c-library", f"{d}/lib", p, "--c-header", f"{d}/x.h"], capture_output=True, text=True)
    if r.returncode: T["notrun"] += 1; T["why"] = r.stderr[:300]; "-w" in sys.argv and print(r.stderr[:400], text); continue
    open(f"{d}/m.c", "w").write(MAIN); subprocess.run(["clang", "-std=c17", "-D_GNU_SOURCE", "-O1", "-w", "-o", f"{d}/m", f"{d}/m.c", f"{d}/lib.c", *([f"{d}/lib_extern.c"] if os.path.exists(f"{d}/lib_extern.c") else []), "-I", d], check=True); q = subprocess.run([f"{d}/m"], capture_output=True, text=True, timeout=60)
    if q.returncode: print("run", q.returncode); T["notrun"] += 1; continue
    lies, stops, armlies, *failed = map(int, q.stdout.split()); T["run"] += 1; wrong = set(failed) & set(had); T["FACTS"] += lies > 0; T["CALLERS"] += bool(wrong); T["ARMS"] += armlies > 0
    if (lies or wrong or armlies) and not OWN: print("LIE", lies, wrong, armlies, t, "\n----\n", text); break
print(T)

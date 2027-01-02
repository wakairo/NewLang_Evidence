#!/usr/bin/env python3
"""Runs what remaining.py tells as known. usage: truth.py NEWLANGC SEED PROGRAMS
Makes random refused programs, puts the missing conditions in as asserts, and before each of them a call of C for every fact that is told as
known and is false in the run. Then it runs them for many inputs. Not one such call may come."""
import os, random, subprocess, sys, tempfile
import importlib.util
_s = importlib.util.spec_from_file_location('remaining', os.environ.get('REMAINING') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'remaining.py')); M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
cc, seed, count = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed); d = tempfile.mkdtemp(); T = dict(programs=0, accepted=0, other=0, late=0, facts=0, run=0, notrun=0, stops=0, LIES=0); OWN = len(sys.argv) > 4   # with a 4th argument: a wrong fact is added, which must be found
def expr(V, k=0):
    x = R.random()
    if x < .3 or k > 2: return R.choice(V)
    if x < .4: return f"u8({R.randrange(1, 40)})"
    if x < .5: return f"{R.choice(['low', 'mid'])}({R.choice(V)})"
    if x < .7: return f"{R.choice(V)} {R.choice('%/')} u8({R.randrange(2, 30)})"
    if x < .8: return f"{R.choice(V)} {R.choice('+-')} {R.choice(V)} {R.choice('+-')} u8({R.randrange(1, 30)})"
    return f"{R.choice(V)} {R.choice('++-*')} {R.choice(V + [f'low({R.choice(V)})'])}"
def block(V, k):
    V = list(V); S = ""
    for _ in range(R.randrange(1, 3)):
        v = f"v{R.randrange(10**6)}"; x = R.random()
        if x < .5: S += f"let {v} = {expr(V)}; "
        elif x < .75: S += f"let {v} = if ({R.choice(V)} {R.choice(['<', '<=', '>', '!='])} {R.choice([R.choice(V), 'u8(%d)' % R.randrange(1, 200)])}) {{ {expr(V)} }} else {{ {expr(V)} }}; "
        else: i, j = f"i{v}", f"j{v}"; S += f"let {v} = loop ({i} = u8(0), {j} = {R.choice(V)}) {{ if ({i} < u8({R.randrange(1, 9)})) {{ continue({i} + u8(1), {expr(V + [i, j, j])}); }} else {{ break {j}; }} }}; "
        V.append(v)
    if k and R.random() < .5: return S + f"if ({R.choice(V)} < {R.choice(V)}) {{ {block(V, k - 1)} }} else {{ {expr(V)} }}"
    return S + expr(V)
for n in range(count):
    t = f"fn low(x: u8) -> u8 {{ x % u8({R.randrange(2, 40)}) }}\nfn mid(x: u8) -> u8 {{ x / u8({R.randrange(2, 9)}) }}\nexport(c) fn go(a: u8, b: u8) -> u8 {{ {block(['a', 'b'], 2)} }}\n"
    T["programs"] += 1; s = M.Source(cc, t, "check")
    if s.check([]) is None: T["accepted"] += 1; continue
    F = []; last = M.find(s, F)
    if last: T["other"] += 1; "-w" in sys.argv and print(last[3:7], s.at(last[0]), last[8], "\n", s.made([e for f in F for e in f["edits"]])[0]); continue
    E = []
    try: known = [M.known(s, F, f) for f in F]
    except M.Late: T["late"] += 1; continue
    for f, K in zip(F, known):
        K += ["a < u8(200)"] if OWN else []; T["facts"] += len(K); E += [(f["where"], f["where"], "".join(f"if ({k}) {{ unit }} else {{ mark() }}; " for k in K))]
    E += [e for f in F for e in f["edits"]]; text = "unchecked extern(c) fn mark() -> unit;\n" + s.made(E)[0]; p = f"{d}/a.nl"; open(p, "w").write(text); open(f"{d}/x.h", "w").write("void mark(void);\n")
    r = subprocess.run([cc, "--emit-c-library", f"{d}/lib", p, "--c-header", f"{d}/x.h"], capture_output=True, text=True)
    if r.returncode: T["notrun"] += 1; T["why"] = r.stderr[:300]; continue
    open(f"{d}/m.c", "w").write('#include <stdio.h>\n#include <signal.h>\n#include <setjmp.h>\n#include "lib.h"\nstatic sigjmp_buf j; static int lies, stops; void mark(void) { lies++; }\nstatic void h(int s) { (void)s; siglongjmp(j, 1); }\nint main(void) { signal(SIGABRT, h); signal(SIGILL, h); signal(SIGTRAP, h); for (volatile int a = 0; a < 256; a += 5) for (volatile int b = 0; b < 256; b += 5) { if (sigsetjmp(j, 1)) stops++; else go((unsigned char)a, (unsigned char)b); } printf("%d %d", lies, stops); return 0; }\n')
    subprocess.run(["clang", "-std=c17", "-D_GNU_SOURCE", "-O1", "-w", "-o", f"{d}/m", f"{d}/m.c", f"{d}/lib.c", *([f"{d}/lib_extern.c"] if os.path.exists(f"{d}/lib_extern.c") else []), "-I", d], check=True); q = subprocess.run([f"{d}/m"], capture_output=True, text=True)
    if q.returncode: print("run", q.returncode); T["notrun"] += 1; continue
    lies, stops = map(int, q.stdout.split()); T["run"] += 1; T["stops"] += stops > 0; T["LIES"] += lies > 0
    if lies and not OWN: print("LIE", text); break
print(T)

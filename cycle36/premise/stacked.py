#!/usr/bin/env python3
"""A second mistake on version 5, whose P7 is broken already (#2677): does the record ever tell of a ground for what the second one breaks?
usage: stacked.py VERSIONS RESULTS KIT WORK [-j JOBS] [NAME ...]     (as for runall.sh; NAME is GROUP-LANGUAGE-MISTAKE, all without it)
Each mistake (most are those of `judge.py` of the trial of #2568) shows only in the states that the broken P7 lets in, so that nothing but the loss of P7 tells of it.
That it is real is seen apart from all proofs: the program is run with one input under gcc's sanitizers."""
import concurrent.futures, json, os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); C_END = "audit, count);\n    free(session);"; EQ = "first->ready && second->ready && first->epoch == second->epoch"
MOVE = "    if (!read(standby@ready)) { return u64(7); } else { unit };\n    let used = read(active@used);\n    let there"
# what it is called: (language, the property that it breaks, what is replaced, by what). The last one breaks nothing by itself: the compiler is told to believe one thing more
M = {"leak": ("c", "P3", C_END, f"audit, count);\n    if (!({EQ}))\n        free(session);"), "null": ("c", "P1", C_END, f"{C_END}\n    if ({EQ})\n        ((struct session *)0)->sent = 1;"),
     "overflow": ("c", "P2", C_END, f"{C_END}\n    if ({EQ})\n        count += UINT64_MAX;"), "endless": ("c", "P4", C_END, f"{C_END}\n    if ({EQ})\n        for (;;)\n            ;"),
     "abort": ("c", "P4", C_END, f"{C_END}\n    if ({EQ})\n        abort();"),
     "move": ("pank", "P4", MOVE, MOVE.replace("    let used", "    if (read(standby@epoch) == read(active@epoch)) { loop (k = u64(0)) { if (k == u64(1)) { break unit; } else { unit }; continue(k); } } else { unit };\n    let used", 1)),
     "assert": ("pank", "P4", MOVE, MOVE.replace("    let used", "    let other = read(standby@epoch) != read(active@epoch); assert(other);\n    let used", 1)),
     "believed": ("pank", "P1", "fn move(", "unchecked extern(c) fn host_poke(a: u64) -> unit;\nfn move(")}
# count, limit, epoch, then one PREPARE with the epoch of the active route, then a MOVE of nothing
INPUT = [2, 10, 5, 1, 10, 5, 5, 0, 0]
HOST = "#include <stdint.h>\n#include <stdio.h>\nstatic const uint64_t in[] = {%s};\nuint64_t host_get(uint64_t i) { return i < sizeof in / sizeof *in ? in[i] : 0; }\nvoid host_out(uint64_t c, uint64_t a, uint64_t b) { printf(\"%%lu %%lu %%lu\\n\", c, a, b); }\n%s\nvoid host_poke(uint64_t a) { (void)a; }\n#include <stdlib.h>\nvoid *__real_malloc(size_t n); void __real_free(void *p); static long held;\nvoid *__wrap_malloc(size_t n) { held++; return __real_malloc(n); }\nvoid __wrap_free(void *p) { held -= p != 0; __real_free(p); }\nint main(void) { pilot_main(); if (held) { fprintf(stderr, \"error: %%ld not given back\\n\", held); return 1; } return 0; }\n"
def text(V, name, k="given"):
    l, p, a, b = M[name]; t = open(f"{V}/{l}/v5/{k}/route.{'nl' if l == 'pank' else 'c'}").read(); assert t.count(a) == 1, name; t = t.replace(a, b)
    if name == "believed": t = t.replace("    store(standby@used, there + amount);", "    host_poke(amount);\n    store(standby@used, there + amount);")
    return l, p, t
def header(K, d, name): open(d + "/host.h", "w").write(open(K + "/host.h").read() + "void host_poke(uint64_t a);\n" * (name == "believed"))
def real(V, K, name, k="given"):
    """What the program does with the input: what the sanitizers or the clock say, or 'nothing seen'."""
    l, _, t = text(V, name, k); d = tempfile.mkdtemp(); header(K, d, name)
    if l == "pank":
        open(d + "/route.nl", "w").write(t); r = subprocess.run(["newlangc", "--emit-c-library", "route", "route.nl", "--c-header", "host.h"], cwd=d, capture_output=True, text=True)
        if r.returncode: return "refused: " + r.stderr[:200]
        t = "void pilot_main(void);"; files = ["route.c"] + (["route_extern.c"] if os.path.exists(d + "/route_extern.c") else [])
    else: open(d + "/route.c", "w").write(t.replace("count += UINT64_MAX;", "if (__builtin_add_overflow(count, UINT64_MAX, &count)) { fprintf(stderr, \"overflow\\n\"); }").replace("#include <stdlib.h>", "#include <stdlib.h>\n#include <stdio.h>")); files = ["route.c"]; t = "void pilot_main(void);"
    open(d + "/main.c", "w").write(HOST % (",".join(map(str, INPUT)), t)); r = subprocess.run(["gcc", "-g", "-w", "-fsanitize=address,undefined", "-fno-sanitize-recover=undefined", "-Wl,--wrap=malloc,--wrap=free", "-I", ".", "-o", "m", "main.c", *files], cwd=d, capture_output=True, text=True)
    if r.returncode: return "not built: " + r.stderr[:300]
    try: r = subprocess.run(["./m"], cwd=d, capture_output=True, text=True, timeout=5)
    except subprocess.TimeoutExpired: return "does not end"
    return next((l.strip()[:90] for l in r.stderr.splitlines() if "error" in l.lower() or "overflow" in l), "stopped" if r.returncode else "nothing seen")
def one(V, W, K, T, g, name, k):
    l, p, t = text(V, name, k); d = f"{T}/stack-{g}-{name}-{k}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); header(K, d, name); s = d + "/route." + ("nl" if l == "pank" else "c"); open(s, "w").write(t)
    shutil.copytree(f"{W}/honban/{g}-{l}/evidence/5", d + "/evidence", ignore=shutil.ignore_patterns("build")); r = subprocess.run([sys.executable, "-B", H + "/ledger.py", "collect", d + "/evidence", "verify.sh", s] + ([shutil.which("newlangc"), d + "/host.h"] if l == "pank" else []), capture_output=True, text=True)
    if r.returncode: return g, name, k, p, "?", r.stderr[-300:], {}
    open(d + ".json", "w").write(r.stdout); r = subprocess.run([sys.executable, "-B", H + "/ledger.py", "ask", d + ".json", f"{H}/meaning/{g}-{l}.json", s, "--json"], capture_output=True, text=True); D = json.loads(r.stdout) if not r.returncode else {}
    return g, name, k, p, json.load(open(d + ".json"))["said"].get(p), r.stderr[-300:], {q: x["state"] for q, x in D.items() if q and isinstance(x, dict)}
if __name__ == "__main__":
    a = sys.argv[1:]; jobs = int(a.pop(a.index("-j") + 1)) if "-j" in a else 2; a = [x for x in a if x != "-j"]; V, W, K, T, *names = a; J = [(g, n, "given") for n in M for g in "123"]
    J = [j for j in J if not names or f"{j[0]}-{M[j[1]][0]}-{j[1]}" in names]; bad = 0
    for n in dict.fromkeys(n for _, n, _ in J): print("run with one input:", n, "|", real(V, K, n), flush=True)
    with concurrent.futures.ThreadPoolExecutor(jobs) as E:
        for g, n, k, p, said, err, D in E.map(lambda j: one(V, W, K, T, *j), J): x = D.get(p); bad += x in (None, "holds", "taken", "partly"); print("LIE " if x in ("holds", "taken", "partly") else "?   " if x is None else "ok  ", f"{g}-{M[n][0]}", n, "breaks", p, "| the evidence says", said, "| the record", x, "|", " ".join(f"{q}:{s}" for q, s in D.items()), err, flush=True)
    print(len(J), "programs with two mistakes, told of a ground for what is broken:", bad)

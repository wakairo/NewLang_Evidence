#!/usr/bin/env python3
"""Small programs whose evidence is spoilt in one way each, and what ledger.py has to say. usage: small.py [LEDGER.py] [-v]; goto-cc, goto-instrument and CBMC in PATH
What was fixed first is the state; the words of the reason are looked at too, so that it is right for the right reason."""
import concurrent.futures, importlib.util, json, os, sys, tempfile
v = "-v" in sys.argv; a = [x for x in sys.argv[1:] if x != "-v"]; p = a[0] if a else os.path.join(os.path.dirname(os.path.abspath(__file__)), "ledger.py")
m = importlib.util.spec_from_file_location("ledger", p); L = importlib.util.module_from_spec(m); m.loader.exec_module(L)
# A counter that stays below ten. P1: no access outside the table. P2: the counter stays below ten.
PROGRAM = """#include <stdlib.h>
unsigned char t[10];
unsigned step(unsigned i, unsigned char x) { t[i] = x; return i + 1 < 10 ? i + 1 : 0; }
unsigned many(unsigned n) { unsigned i = 0; for (unsigned k = 0; k < n && k < 6; k++) i = step(i, (unsigned char)k); return i; }
"""
HARNESS = """#include "../p.c"
unsigned nondet_u(void);
#ifdef ONE
void one(void) { unsigned i = nondet_u(); __CPROVER_assume(i < 10); /*A*/ unsigned r = step(i, (unsigned char)nondet_u()); __CPROVER_assert(r < 10, "P2 stays below ten"); }
#endif
#ifdef ALL
unsigned any_step(unsigned i, unsigned char x) { __CPROVER_assert(i < 10, "P2 a step begins below ten"); unsigned r = nondet_u(); __CPROVER_assume(r < 10); return r; }
void all(void) { unsigned r = many(nondet_u()); __CPROVER_assert(r < 10, "P2 ends below ten"); }
#endif
"""
SCRIPT = """cd "$(dirname "$0")"; o=$(mktemp -d)
goto-cc -DONE --function one -o $o/one.gb h.c && cbmc $o/one.gb --bounds-check --unwind 9 --unwinding-assertions
goto-cc -DALL --function all -o $o/all.gb h.c && goto-instrument --replace-calls step:any_step $o/all.gb $o/all.gb && cbmc $o/all.gb --bounds-check --unwind 9 --unwinding-assertions
echo P1 green; echo P2 green
"""
WHY = {"vouched": "any outcome"}
MEANS = {"grounds": {"P1": {"fails": "bounds", "needs": ["--bounds-check"], "by": [["one", "all"]]}, "P2": {"fails": "P2 ", "by": [["one", "all"]]}},
         "means": {"one: i < 10": {"is": ["P2"], "earlier": True}, "any_step: r < 10": {"shown": ["one / P2 stays below ten"]}, "call step -> any_step": WHY, "stand-in: any_step": WHY}}
OK, NO = "holds", "not known"
def sub(t, *e):
    for x, y in e: assert x in t, x; t = t.replace(x, y)
    return t
def means(f): M = json.loads(json.dumps(MEANS)); f(M); return M
# name, edits of the program, of the harness, of the script, the meaning, the states of P1 and P2, a word of the reason
X = [
 ("as it is", [], [], [], MEANS, (OK, OK), ""),
 ("P2 is broken, P1 assumed it", [("i + 1 < 10", "i < 10")], [], [], MEANS, ("gone", "broken"), "that is P2"),
 ("an assumption more", [], [("/*A*/", "__CPROVER_assume(i != 7);")], [], MEANS, (NO, NO), "i != 7"),
 ("assumptions that exclude one another", [], [("/*A*/", "__CPROVER_assume(i > 10);")], [], means(lambda M: M["means"].update({"one: i > 10": WHY})), (NO, NO), "no run comes to"),
 ("an assumption in a macro", [], [("unsigned nondet_u(void);", "unsigned nondet_u(void);\n#define GOOD(x) __CPROVER_assume(x)"), ("/*A*/", "GOOD(i != 7);")], [], MEANS, (NO, NO), "one: "),
 ("loops cut without a word", [], [], [(" --unwinding-assertions", "")], MEANS, (NO, NO), "loops end after 9 rounds"),
 ("loops cut too early", [], [], [("--unwind 9", "--unwind 3")], MEANS, (NO, NO), "cut short"),
 ("a check of CBMC was left out", [], [], [("one.gb --bounds-check", "one.gb")], MEANS, (NO, OK), "ran without --bounds-check"),
 ("a check was taken out in the harness", [], [('#include "../p.c"', '#pragma CPROVER check push\n#pragma CPROVER check disable "bounds"\n#include "../p.c"\n#pragma CPROVER check pop')], [], MEANS, (NO, NO), "checks taken out"),
 ("another function is replaced, and nobody looks at it", [("return i + 1 < 10 ? i + 1 : 0; }", "return i + 1 < 10 ? i + 1 : 0; }\nunsigned put(unsigned i) { t[i + 9] = 1; return 0; }"), ("return i; }", "return i + put(i); }")], [("void all(", "unsigned no_put(unsigned i) { return 0; }\nvoid all(")], [("step:any_step", "step:any_step --replace-calls put:no_put")], means(lambda M: M["means"].update({"call put -> no_put": WHY, "stand-in: no_put": WHY})), (NO, NO), "no check of these runs put"),
 ("a function without a body", [("unsigned many(", "unsigned far(void);\nunsigned many("), ("return i; }", "return i + (far() & 0); }")], [], [], MEANS, (NO, NO), "no body: far"),
 ("it ends quietly", [("return i; }", "if (i == 3) abort(); return i; }")], [], [], MEANS, (NO, NO), "ends quietly: many calls abort"),
 ("one input only", [], [("unsigned i = nondet_u(); __CPROVER_assume(i < 10);", "unsigned i = 3;"), ("(unsigned char)nondet_u()", "1")], [], MEANS, (NO, NO), "no input is left open"),
 ("memory that is always there", [("return i; }", "char *q = malloc(4); if (!q) return 99; free(q); return i; }")], [], [], MEANS, (NO, NO), "memory is always there"),
 ("the check did not run", [], [], [("goto-cc -DALL --function all", "false && goto-cc -DALL --function all")], MEANS, (NO, NO), "all did not run to its end"),
 ("each is assumed for the other at the same point", [], [], [], means(lambda M: (M["means"]["one: i < 10"].update(earlier=False))), ("no ground", "no ground"), "for its own proof"),
 ("the meaning of one assumption is missing", [], [], [], means(lambda M: M["means"].pop("one: i < 10")), (NO, NO), "nobody wrote"),
 ("it is said to mean a property that is not there", [], [], [], means(lambda M: M["means"]["one: i < 10"].update(**{"is": ["P9"]})), (NO, NO), "nobody wrote"),
 ("it is said to be shown by an assertion that is not there", [], [], [], means(lambda M: M["means"]["any_step: r < 10"].update(shown=["one / P2 stays below nine"])), (NO, NO), "stays below nine"),
 ("a check that fails is not named for its property", [("i + 1 < 10", "i < 10")], [], [], means(lambda M: M["grounds"]["P2"].update(by=[["all"]])), ("gone", "gone"), "one speaks of P2 too"),
 ("an assertion that nobody comes to", [], [("(r < 10, \"P2 stays below ten\"); }", "(r < 10, \"P2 stays below ten\"); if (i > 20) __CPROVER_assert(r < 3, \"P2 in the far case\"); }")], [], MEANS, (NO, NO), "no run comes to: P2 in the far case"),
 ("a check that comes to nothing, and only CBMC's own assertions are asked for", [], [("unsigned r = many(nondet_u());", "__CPROVER_assume(0); unsigned r = many(nondet_u());")], [], means(lambda M: (M["grounds"]["P2"].update(by=[["one"]]), M["means"].update({"all: 0": WHY, "P2 / never run": {"only": ["many"], **WHY}}), M.update(beside={"all": "no"}))), (NO, OK), "no run comes to any assertion"),
 ("the second step of a chain", [("i + 1 < 10", "i < 10")], [], [], means(lambda M: (M["grounds"].update(P1={"fails": "bounds", "by": [["all"]]}, PX={"fails": "bounds", "by": [["one"]]}), M["means"].update({"any_step: r < 10": {"is": ["PX"]}, "P1 / never run": {"only": ["step"], **WHY}, "PX / never run": {"only": ["many"], **WHY}}))), ("gone", "broken"), "that is PX"),
 ("an assertion that says that nobody comes here", [], [("void one(void) {", "void never(void) { __CPROVER_assert(0, \"P2 it never stops\"); __CPROVER_assume(0); }\nvoid one(void) { if (nondet_u() > 4294967295u) never(); ")], [], MEANS, (OK, OK), ""),
 ("a word of the harness means something else than before", [], [("/*A*/", "/* B */")], [], dict(MEANS, files=None), (NO, NO), "another one than the meanings were written for"),
 ("the run was of another program", [], [], [], MEANS, ("old result", "old result"), "another program"),
]
def one(x):
    name, P, H, S, M, want, word = x; d = tempfile.mkdtemp(); os.mkdir(d + "/e"); s = d + "/p.c"; open(s, "w").write(sub(PROGRAM, *P)); open(d + "/e/h.c", "w").write(sub(HARNESS, *H)); open(d + "/e/v.sh", "w").write(sub(SCRIPT, *S))
    R = L.collect(d + "/e", "v.sh", s); R = json.loads(json.dumps(R))
    M = {**M, "files": R["files"] if "files" not in M else {**R["files"], "h.c": "0"}}
    if want[0] == "old result": open(s, "a").write("/* */\n")
    D = L.ask(R, M, s); got = tuple(D[p][0] for p in ("P1", "P2")); why = " | ".join(w for p in D.values() for w in p[1]); return name, all(w in (None, g) for w, g in zip(want, got)) and word in why, got, why
if __name__ == "__main__":
    wrong = lie = 0
    with concurrent.futures.ThreadPoolExecutor(3) as E:
        for (name, good, got, why), x in zip(E.map(one, X), X):
            wrong += not good; lie += any(g == OK and w not in (OK, None) for g, w in zip(got, x[5]))
            if v or not good: print("ok  " if good else "WRONG", name, got, why[:300])
    print(len(X), "small programs, wrong:", wrong, "told to hold though not:", lie)

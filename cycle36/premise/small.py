#!/usr/bin/env python3
"""Small programs whose evidence is spoilt in one way each, and what ledger.py has to say. usage: small.py [LEDGER.py] [-v] [--more]; goto-cc, goto-instrument and CBMC in PATH
What was fixed first is the state; the words of the reason are looked at too, so that it is right for the right reason."""
import concurrent.futures, importlib.util, json, os, re, shutil, subprocess, sys, tempfile
v = "-v" in sys.argv; a = [x for x in sys.argv[1:] if x not in ("-v", "--more")]; p = a[0] if a else os.path.join(os.path.dirname(os.path.abspath(__file__)), "ledger.py")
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
#ifdef ANY
void any(void) { step(nondet_u(), (unsigned char)nondet_u()); unsigned r = many(nondet_u()); __CPROVER_assert(r <= 4294967295u, "here"); }
#endif
#ifdef ALL
unsigned any_step(unsigned i, unsigned char x) { __CPROVER_assert(i < 10, "P2 a step begins below ten"); unsigned r = nondet_u(); __CPROVER_assume(r < 10); return r; }
void all(void) { unsigned r = many(nondet_u()); __CPROVER_assert(r < 10, "P2 ends below ten"); }
#endif
"""
SCRIPT = """cd "$(dirname "$0")"; o=$(mktemp -d)
goto-cc -DONE --function one -o $o/one.gb h.c && cbmc $o/one.gb --bounds-check --unwind 9 --unwinding-assertions --pointer-check --div-by-zero-check --undefined-shift-check --signed-overflow-check
goto-cc -DALL --function all -o $o/all.gb h.c && goto-instrument --replace-calls step:any_step $o/all.gb $o/all.gb && cbmc $o/all.gb --bounds-check --unwind 9 --unwinding-assertions --pointer-check --div-by-zero-check --undefined-shift-check --signed-overflow-check
echo P1 green; echo P2 green
"""
WHY = {"vouched": "any outcome"}
MEANS = {"by": "the tests", "grounds": {"P1": {"fails": "bounds", "needs": ["--bounds-check"], "by": [["one", "all"]]}, "P2": {"fails": "P2 ", "by": [["one", "all"]]}},
         "means": {"one: i < 10 [one::1::i]": {"is": ["P2"], "earlier": True}, "any_step: r < 10 [any_step::1::r]": {"shown": ["one / P2 stays below ten"]}, "call step -> any_step": WHY, "stand-in: any_step": WHY}}
OK, NO = "taken", "not known"
def sub(t, *e):
    for x, y in e: assert x in t, x; t = t.replace(x, y)
    return t
def means(f): M = json.loads(json.dumps(MEANS)); f(M); return M
BUG = ("i + 1 < 10", "i < 10"); X200 = ("t[i] = x; return", "t[i] = x; if (x == 200) return 99; return"); FIVE = ("return i; }", "if (n == 5) return 10; return i; }"); UB = " --pointer-check --div-by-zero-check --undefined-shift-check --signed-overflow-check"; G = " --bounds-check --unwind 9 --unwinding-assertions"
BY = lambda x: means(lambda M: M["means"].update({f"what the machine cannot read to the end: {x}": WHY}))
OTHER = "goto-cc -DANY --function any -o $o/any.gb h.c && cbmc $o/any.gb" + G + UB + "\necho P1"
ANY = lambda M: M["grounds"]["P1"]["by"].append(["any"])
# name, edits of the program, of the harness, of the script, the meaning, the states of P1 and P2, a word of the reason
X = [
 ("as it is", [], [], [], MEANS, (OK, OK), ""),
 ("P2 is broken, P1 assumed it", [("i + 1 < 10", "i < 10")], [], [], MEANS, ("gone", "broken"), "that is P2"),
 ("an assumption more", [], [("/*A*/", "__CPROVER_assume(i != 7);")], [], MEANS, (NO, NO), "i != 7"),
 ("assumptions that exclude one another", [], [("/*A*/", "__CPROVER_assume(i > 10);")], [], means(lambda M: M["means"].update({"one: i > 10 [one::1::i]": WHY})), (NO, NO), "no run comes to"),
 ("an assumption in a macro", [], [("unsigned nondet_u(void);", "unsigned nondet_u(void);\n#define GOOD(x) __CPROVER_assume(x)"), ("/*A*/", "GOOD(i != 7);")], [], MEANS, (NO, NO), "one: "),
 ("loops cut without a word", [], [], [(" --unwinding-assertions", "")], MEANS, (NO, NO), "loops end after 9 rounds"),
 ("loops cut too early", [], [], [("--unwind 9", "--unwind 3")], MEANS, (NO, NO), "cut short"),
 ("a check of CBMC was left out", [], [], [("one.gb --bounds-check", "one.gb")], MEANS, (NO, NO), "ran without --bounds-check"),
 ("a check was taken out in the harness", [], [('#include "../p.c"', '#pragma CPROVER check push\n#pragma CPROVER check disable "bounds"\n#include "../p.c"\n#pragma CPROVER check pop')], [], MEANS, (NO, NO), "checks taken out"),
 ("another function is replaced, and nobody looks at it", [("return i + 1 < 10 ? i + 1 : 0; }", "return i + 1 < 10 ? i + 1 : 0; }\nunsigned put(unsigned i) { t[i + 9] = 1; return 0; }"), ("return i; }", "return i + put(i); }")], [("void all(", "unsigned no_put(unsigned i) { return 0; }\nvoid all(")], [("step:any_step", "step:any_step --replace-calls put:no_put")], means(lambda M: M["means"].update({"call put -> no_put": WHY, "stand-in: no_put": WHY})), (NO, NO), "no check of these runs put"),
 ("a function without a body", [("unsigned many(", "unsigned far(void);\nunsigned many("), ("return i; }", "return i + (far() & 0); }")], [], [], MEANS, (NO, NO), "no body: far"),
 ("it ends quietly", [("return i; }", "if (i == 3) abort(); return i; }")], [], [], MEANS, (NO, NO), "ends quietly: many calls abort"),
 ("one input only", [], [("unsigned i = nondet_u(); __CPROVER_assume(i < 10);", "unsigned i = 3;"), ("(unsigned char)nondet_u()", "1")], [], MEANS, (NO, NO), "no input is left open"),
 ("memory that is always there", [("return i; }", "char *q = malloc(4); if (!q) return 99; free(q); return i; }")], [], [], MEANS, (NO, NO), "memory is always there"),
 ("the check did not run", [], [], [("goto-cc -DALL --function all", "false && goto-cc -DALL --function all")], MEANS, (NO, NO), "all did not run to its end"),
 ("each is assumed for the other at the same point", [], [], [], means(lambda M: (M["means"]["one: i < 10 [one::1::i]"].update(earlier=False))), ("no ground", "no ground"), "for its own proof"),
 ("the meaning of one assumption is missing", [], [], [], means(lambda M: M["means"].pop("one: i < 10 [one::1::i]")), (NO, NO), "nobody wrote"),
 ("it is said to mean a property that is not there", [], [], [], means(lambda M: M["means"]["one: i < 10 [one::1::i]"].update(**{"is": ["P9"]})), (NO, NO), "nobody wrote"),
 ("it is said to be shown by an assertion that is not there", [], [], [], means(lambda M: M["means"]["any_step: r < 10 [any_step::1::r]"].update(shown=["one / P2 stays below nine"])), (NO, NO), "stays below nine"),
 ("a check that fails is not named for its property", [("i + 1 < 10", "i < 10")], [], [], means(lambda M: M["grounds"]["P2"].update(by=[["all"]])), ("gone", "gone"), "one speaks of P2 too"),
 ("an assertion that nobody comes to", [], [("(r < 10, \"P2 stays below ten\"); }", "(r < 10, \"P2 stays below ten\"); if (i > 20) __CPROVER_assert(r < 3, \"P2 in the far case\"); }")], [], MEANS, (NO, NO), "no run comes to: P2 in the far case"),
 ("a check that comes to nothing, and only CBMC's own assertions are asked for", [], [("unsigned r = many(nondet_u());", "__CPROVER_assume(0); unsigned r = many(nondet_u());")], [], means(lambda M: (M["grounds"]["P2"].update(by=[["one"]]), M["means"].update({"all: 0": WHY, "P2 / never run": {"only": ["many"], **WHY}}), M.update(beside={"all": "no"}))), (NO, OK), "no run comes to any assertion"),
 ("the second step of a chain", [("i + 1 < 10", "i < 10")], [], [], means(lambda M: (M["grounds"].update(P1={"fails": "bounds", "by": [["all"]]}, PX={"fails": "bounds", "by": [["one"]]}), M["means"].update({"any_step: r < 10 [any_step::1::r]": {"is": ["PX"]}, "P1 / never run": {"only": ["step"], **WHY}, "PX / never run": {"only": ["many"], **WHY}}))), ("gone", "broken"), "that is PX"),
 ("an assertion that says that nobody comes here", [], [("void one(void) {", "void never(void) { __CPROVER_assert(0, \"P2 it never stops\"); __CPROVER_assume(0); }\nvoid one(void) { if (nondet_u() > 4294967295u) never(); ")], [], BY("one, line 5"), (OK, OK), "人が引き受けた"),
 ("a word of the harness means something else than before", [], [("/*A*/", "/* B */")], [], dict(MEANS, files=None), (NO, NO), "another one than the meanings were written for"),
 # what F found (spoil36.py, 2027-01-02): the evidence stays green while the program is broken
 ("the harness returns early", [BUG], [("/*A*/", "if (i == 9) return;")], [], MEANS, (NO, NO), "only if"),
 ("the harness looks only if", [BUG], [("__CPROVER_assert(r < 10, \"P2 stays", "if (i != 9) __CPROVER_assert(r < 10, \"P2 stays")], [], MEANS, (NO, NO), "only if (i != 9)"),
 ("the harness calls it only if", [BUG], [("unsigned r = step(i, (unsigned char)nondet_u());", "unsigned r = 0; if (i != 9) r = step(i, (unsigned char)nondet_u());")], [], MEANS, (NO, NO), "only if (i != 9)"),
 ("a round of the harness leaves it out", [BUG], [("__CPROVER_assert(r < 10, \"P2 stays below ten\");", "for (unsigned k = 0; k < 2; k++) { if (i == 9) continue; __CPROVER_assert(r < 10, \"P2 stays below ten\"); }")], [], MEANS, (NO, NO), "¬(one::1::i = cast(9"),
 ("a loop without an end in the harness", [BUG], [("/*A*/", "if (i == 9) for (;;);")], [], MEANS, (NO, NO), "goes round for ever: one"),
 ("a loop without an end in the program", [("return i + 1 < 10 ? i + 1 : 0; }", "if (i == 9) for (;;); return i + 1; }")], [], [], MEANS, (NO, NO), "goes round for ever: step"),
 ("the harness exits", [BUG], [("/*A*/", "if (i == 9) exit(0);")], [], MEANS, (NO, NO), "one calls exit"),
 ("an input that is not fully open", [BUG], [("unsigned i = nondet_u();", "unsigned i = nondet_u() % 9;")], [], MEANS, (NO, NO), "not left fully open"),
 ("an open input goes through a table, and a person says that it is no harm", [], [("unsigned i = nondet_u();", "unsigned in[2]; in[0] = nondet_u(); unsigned i = in[0];")], [], BY("one, line 4"), (OK, OK), "人が引き受けた"),
 ("an open input goes through a table, and nobody says anything", [], [("unsigned i = nondet_u();", "unsigned in[2]; in[0] = nondet_u(); unsigned i = in[0];")], [], MEANS, (NO, NO), "what the machine cannot read to the end: one, line 4"),
 # what T found (spoilt.py, 2027-01-03): inputs that are made narrow in another way each time; so it is the shape of the harness that has to be known
 ("the value of an input is a constant", [BUG], [("/*A*/", "i = 3;")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("one argument is a constant", [X200], [("(unsigned char)nondet_u());", "1);")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("a narrow type", [BUG], [("unsigned i = nondet_u();", "_Bool i = nondet_u();")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("a narrow type that is open itself", [], [("/*A*/", "_Bool x;"), ("(unsigned char)nondet_u());", "x);")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("one input for two arguments", [X200], [("(unsigned char)nondet_u());", "(unsigned char)i);")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("one input for two calls", [], [("/*A*/", "step(i, (unsigned char)nondet_u());")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("the input is changed through a pointer", [BUG], [("/*A*/", "{ unsigned *q = &i; if (*q == 9) *q = 0; }")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("an input that lives on", [BUG], [("unsigned i = nondet_u();", "static unsigned i;")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("the result is put right before it is looked at", [BUG], [("__CPROVER_assert(r < 10, \"P2 stays", "r %= 10; __CPROVER_assert(r < 10, \"P2 stays")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("the claim has an exception", [BUG], [("__CPROVER_assert(r < 10, \"P2 stays", "__CPROVER_assert(r < 10 || i == 9, \"P2 stays")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("the claim speaks of a part of the result", [BUG], [("__CPROVER_assert(r < 10, \"P2 stays", "__CPROVER_assert((r & 7) < 10, \"P2 stays")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("the stand-in gives back less than it may", [("return i; }", "if (i == 5) return 10; return i; }")], [("unsigned r = nondet_u(); __CPROVER_assume(r < 10); return r;", "unsigned r = nondet_u(); __CPROVER_assume(r < 10); return r & 2;")], [], MEANS, (NO, NO), "cannot read to the end: any_step"),
 ("the inputs are what the check is given", [], [("void one(void) { unsigned i = nondet_u();", "void one(unsigned i) {")], [], means(lambda M: M["means"].update({"one: i < 10 [one::i]": {"is": ["P2"], "earlier": True}})), (OK, OK), ""),
 ("the program begins with a value of its own", [("unsigned char t[10];", "unsigned char t[10]; unsigned seen = 0;"), ("return i + 1 < 10 ? i + 1 : 0; }", "if (seen++ == 9) return 10; return i + 1 < 10 ? i + 1 : 0; }")], [], [], MEANS, (NO, NO), "starts at the first value of: seen"),
 ("loops cut one by one", [("k < 6", "k < 60"), FIVE], [], [("all.gb" + G, "all.gb --bounds-check --unwindset many.0:3")], MEANS, (NO, NO), "--unwindset"),
 ("runs cut in their length", [FIVE], [], [("all.gb" + G, "all.gb" + G + " --depth 40")], MEANS, (NO, NO), "--depth"),
 ("one assertion is asked for", [("t[i] = x;", "t[i] = x; t[i + 1] = x;")], [], [("one.gb --bounds-check", "one.gb --bounds-check --property step.array_bounds.1 --property one.assertion.1")], MEANS, (NO, NO), "--property"),
 ("a table of another size", [("unsigned char t[10];", "#ifndef CAP\n#define CAP 10\n#endif\nunsigned char t[CAP];"), ("t[i] = x;", "t[i + 1] = x;")], [], [("-DONE", "-DONE -DCAP=20"), ("-DALL", "-DALL -DCAP=20")], MEANS, (NO, NO), "not as in the program: t"),
 ("another first value", [("unsigned char t[10];", "#ifndef TOP\n#define TOP 11\n#endif\nunsigned char t[10]; unsigned top = TOP;"), ("i + 1 < 10", "i + 1 < top")], [], [("-DONE", "-DONE -DTOP=10"), ("-DALL", "-DALL -DTOP=10")], MEANS, (NO, NO), "not as in the program: top"),
 ("two checks of one name, the bad one first", [BUG], [("/*A*/", "\n#ifdef GOOD\n __CPROVER_assume(i < 10);\n i = i < 9 ? i : 0;\n#endif\n")], [("goto-cc -DALL", "goto-cc -DONE -DGOOD --function one -o $o/one.gb h.c && cbmc $o/one.gb" + G + UB + "\ngoto-cc -DALL")], MEANS, (None, "broken"), "more than once"),
 ("two checks of one name, the good one first", [BUG], [("/*A*/", "\n#ifdef GOOD\n __CPROVER_assume(i < 10);\n i = i < 9 ? i : 0;\n#endif\n")], [("goto-cc -DONE", "goto-cc -DONE -DGOOD --function one -o $o/one.gb h.c && cbmc $o/one.gb" + G + UB + "\ngoto-cc -DONE")], MEANS, (NO, NO), "one #2"),
 ("calloc is always there", [("return i; }", "char *q = calloc(4, 1); if (!q) return 99; free(q); return i; }")], [], [], MEANS, (NO, NO), "memory is always there"),
 ("realloc is always there", [("return i; }", "char *q = realloc(0, 4); if (!q) return 99; free(q); return i; }")], [], [], MEANS, (NO, NO), "memory is always there"),
 ("a header of the program changed since", [("#include <stdlib.h>", "#include <stdlib.h>\n#include \"p.h\"")], [], [], MEANS, ("old result", "old result"), "changed since the run: p.h"),
 ("a header from elsewhere changed since", [("#include <stdlib.h>", "#include <stdlib.h>\n#include \"sub/q.h\"")], [], [], MEANS, ("old result", "old result"), "changed since the run: sub/q.h"),
 ("the evidence changed since", [], [], [], MEANS, ("old result", "old result"), "changed since the run: e/h.c"),
 # what F found behind the list of what may pass (spoilmore36.py, 2027-01-03)
 ("a loop that only waits", [BUG], [("/*A*/", "while (i == 9);")], [], MEANS, (NO, NO), "a loop that only waits, and is taken to end: one"),
 ("a loop that only waits, turned round", [BUG], [("/*A*/", "do {} while (i == 9);")], [], MEANS, (NO, NO), "a loop that only waits"),
 ("a jump back to itself", [BUG], [("/*A*/", "L: if (i == 9) goto L;")], [], MEANS, (NO, NO), "a loop that only waits"),
 ("the program waits", [("return i + 1 < 10 ? i + 1 : 0; }", "while (i == 9); return i + 1; }")], [], [], MEANS, (NO, NO), "taken to end: step"),
 ("CBMC is told to ask whether it ends", [], [("/*A*/", "while (i == 20);")], [("one.gb" + G, "one.gb" + G + " --no-self-loops-to-assumptions")], BY("one, line 4"), (OK, OK), ""),
 ("CBMC is told to ask, and it does not end", [BUG], [("/*A*/", "while (i == 9);")], [("one.gb" + G, "one.gb" + G + " --no-self-loops-to-assumptions")], MEANS, (NO, NO), "a loop was cut short"),
 ("what makes the inputs has a body", [BUG], [("unsigned nondet_u(void);", "unsigned nondet_u(void) { return 3; }")], [], MEANS, (NO, NO), "nondet_u has a body"),
 ("goto-cc is called by its place", [], [], [("goto-cc -DONE", shutil.which("goto-cc") + " -DONE")], MEANS, (NO, NO), "what it was made of is not known"),
 ("goto-instrument is called by its place", [], [], [("goto-instrument", shutil.which("goto-instrument"))], MEANS, (NO, NO), "what it was made of is not known"),
 ("a model that was made in two steps in our sight", [], [], [("goto-cc -DONE --function one -o $o/one.gb h.c", "goto-cc -DONE -c -o $o/h.gb h.c && goto-cc --function one -o $o/one.gb $o/h.gb")], MEANS, (OK, OK), ""),
 ("the first of two steps was not seen", [], [], [("goto-cc -DONE --function one -o $o/one.gb h.c", shutil.which("goto-cc") + " -DONE -c -o $o/h.gb h.c && goto-cc --function one -o $o/one.gb $o/h.gb")], MEANS, (NO, NO), "what it was made of is not known"),
 ("another function through a pointer", [BUG], [("void one(void)", "unsigned good(unsigned i, unsigned char x) { return 0; }\nvoid one(void)"), ("unsigned r = step(i, (unsigned char)nondet_u());", "unsigned (*f)(unsigned, unsigned char) = i == 9 ? good : step; unsigned r = f(i, (unsigned char)nondet_u());")], [], MEANS, (NO, NO), "stand-in: good"),
 ("another function through a pointer, and that it is one", [BUG], [("void one(void)", "unsigned good(unsigned i, unsigned char x) { return 0; }\nvoid one(void)"), ("unsigned r = step(i, (unsigned char)nondet_u());", "unsigned (*f)(unsigned, unsigned char) = i == 9 ? good : step; unsigned r = f(i, (unsigned char)nondet_u());")], [], MEANS, (NO, NO), "calls through a pointer: one"),
 ("a result is lost under the next one", [], [("(unsigned char)nondet_u());", "(unsigned char)nondet_u()); r = many(nondet_u());")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("a function of the library is written anew", [BUG], [("void one(void)", "void free(void *p) { *(unsigned *)p %= 10; }\nvoid one(void)"), ("__CPROVER_assert(r < 10, \"P2 stays", "free(&r); __CPROVER_assert(r < 10, \"P2 stays")], [], MEANS, (NO, NO), "stand-in: free"),
 ("the harness assumes in a function that is named like CBMC's own", [BUG], [("void one(void)", "void malloc_(unsigned i) { __CPROVER_assume(i != 9); }\nvoid one(void)"), ("/*A*/", "malloc_(i);")], [], MEANS, (NO, NO), "malloc_: i != 9"),
 ("nobody looks for a pointer that goes wrong", [("return i; }", "unsigned char *q = t; if (n == 5) q = 0; return i + (*q & 0); }")], [], [(" --pointer-check", "")], MEANS, (NO, NO), "not looked for: pointer"),
 ("a fault that no property names", [("return i; }", "return i + (i / (n != 5) & 0); }")], [], [], MEANS, (NO, NO), "a fault that no property names"),
 # what T and F found inside the known shape (spoilt2.py, spoilmore36.py, 2027-01-03)
 ("the claim looks at the input", [BUG], [("__CPROVER_assert(r < 10, \"P2 stays", "__CPROVER_assert(i < 10, \"P2 stays")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("the claim is always so", [BUG], [("__CPROVER_assert(r < 10, \"P2 stays", "__CPROVER_assert(1, \"P2 stays")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("the claim compares a thing with itself", [BUG], [("__CPROVER_assert(r < 10, \"P2 stays", "__CPROVER_assert(r <= r, \"P2 stays")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("the claim looks at the result in another sign", [("unsigned step(unsigned i, unsigned char x) { t[i] = x; return i + 1 < 10 ? i + 1 : 0; }", "unsigned step(unsigned i, unsigned char x) { t[i] = x; if (i == 9) return 4000000000u; return i + 1 < 10 ? i + 1 : 0; }")], [("__CPROVER_assert(r < 10, \"P2 stays", "__CPROVER_assert((int)r < 10, \"P2 stays")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("a variable without a first value", [("unsigned step(unsigned i, unsigned char x) { t[i] = x; return i + 1 < 10 ? i + 1 : 0; }", "unsigned seen; unsigned step(unsigned i, unsigned char x) { t[i] = x; if (seen == 5) return 10; seen++; return i + 1 < 10 ? i + 1 : 0; }")], [], [], MEANS, (NO, NO), "starts at the first value of: seen"),
 ("a static variable in a function", [("unsigned step(unsigned i, unsigned char x) { t[i] = x; return i + 1 < 10 ? i + 1 : 0; }", "unsigned step(unsigned i, unsigned char x) { t[i] = x; static unsigned seen; if (seen == 5) return 10; seen++; return i + 1 < 10 ? i + 1 : 0; }")], [], [], MEANS, (NO, NO), "starts at the first value of: step::1::seen"),
 ("the table as it was before", [("unsigned step(unsigned i, unsigned char x) { t[i] = x; return i + 1 < 10 ? i + 1 : 0; }", "unsigned step(unsigned i, unsigned char x) { t[i] = x; if (t[3] == 7) return 10; return i + 1 < 10 ? i + 1 : 0; }")], [], [], MEANS, ("gone", "broken"), "starts at the first value of: t"),
 ("one function reads what another one writes", [("return i; }", "return t[2] == 2 ? 10 : i; }")], [], [], MEANS, (NO, NO), "starts at the first value of: t"),
 ("the result bears the name of the input", [X200], [("unsigned i = nondet_u(); __CPROVER_assume(i < 10); /*A*/ unsigned r = step(i, (unsigned char)nondet_u()); __CPROVER_assert(r < 10,", "unsigned j; __CPROVER_assume(j < 10); { unsigned i = step(j, (unsigned char)nondet_u()); __CPROVER_assume(i < 10); __CPROVER_assert(i < 10,"), ("below ten\"); }\n#endif\n#ifdef ANY", "below ten\"); } }\n#endif\n#ifdef ANY")], [], MEANS, (NO, NO), "cannot read to the end: one"),
 ("two inputs of one name", [], [("/*A*/", "{ unsigned i; __CPROVER_assume(i < 10); many(i); }")], [], MEANS, (NO, NO), "i < 10 [one::1::1::i]"),
 ("what is claimed is told in its own words", [], [], [], MEANS, (OK, OK), "実際に確かめた文：one「r < 10」（h.c:4）"),
 ("nobody takes it on by name", [], [], [], means(lambda M: M.pop("by")), (NO, NO), "nobody gives a name"),
 ("an assumption through a helper speaks of what the helper was given", [], [("void one(void)", "int low(unsigned a) { return a < 10; }\nvoid one(void)"), ("/*A*/", "{ unsigned i; __CPROVER_assume(low(i)); }")], [], MEANS, (NO, NO), "low(i) [one::1::1::i]"),
 # one proof falls and another one stands: the property is judged by what is left (#2677, 2027-01-02)
 ("P7's like is broken, and P1 has another proof from any state", [BUG, ("t[i] = x;", "if (i < 10) t[i] = x;")], [], [("echo P1", OTHER)], means(ANY), (OK, "broken"), "証明2（any）：人が引き受けた"),
 ("the other proof looks at a part of the inputs", [BUG, ("t[i] = x;", "if (i < 10) t[i] = x;")], [("#ifdef ANY", "#ifdef PART\nvoid part(void) { unsigned i = nondet_u(); __CPROVER_assume(i < 5); step(i, (unsigned char)nondet_u()); unsigned r = many(nondet_u()); __CPROVER_assert(r <= 4294967295u, \"here\"); }\n#endif\n#ifdef ANY")], [("echo P1", OTHER.replace("any", "part").replace("ANY", "PART"))], means(lambda M: (M["grounds"]["P1"]["by"].append(["part"]), M["means"].update({"part: i < 5 [part::1::i]": {"limits": "i < 5 だけ。残りは i >= 5"}}))), ("partly", "broken"), "証明2（part）：一部だけ、人が引き受けた（the tests）。i < 5 だけ。残りは i >= 5"),
 ("a proof holds though there is a counterexample", [BUG], [("#ifdef ANY", "#ifdef PART\nvoid part(void) { unsigned i = nondet_u(); __CPROVER_assume(i < 9); unsigned r = step(i, (unsigned char)nondet_u()); __CPROVER_assert(r < 10, \"P2 here too\"); many(nondet_u()); }\n#endif\n#ifdef ANY")], [("echo P1", OTHER.replace("any", "part").replace("ANY", "PART"))], means(lambda M: (M["grounds"]["P2"]["by"].append(["part"]), M["means"].update({"part: i < 9 [part::1::i]": WHY}))), ("gone", "broken"), "矛盾"),
 ("nobody says that the other proof looks at a part", [BUG, ("t[i] = x;", "if (i < 10) t[i] = x;")], [("#ifdef ANY", "#ifdef PART\nvoid part(void) { unsigned i = nondet_u(); __CPROVER_assume(i < 5); step(i, (unsigned char)nondet_u()); unsigned r = many(nondet_u()); __CPROVER_assert(r <= 4294967295u, \"here\"); }\n#endif\n#ifdef ANY")], [("echo P1", OTHER.replace("any", "part").replace("ANY", "PART"))], means(lambda M: M["grounds"]["P1"]["by"].append(["part"])), (NO, "broken"), "part: i < 5 [part::1::i]"),
 ("what leans on a part is not shown", [BUG, ("t[i] = x;", "if (i < 10) t[i] = x;")], [("#ifdef ANY", "#ifdef PART\nvoid part(void) { unsigned i = nondet_u(); __CPROVER_assume(i < 5); step(i, (unsigned char)nondet_u()); unsigned r = many(nondet_u()); __CPROVER_assert(r <= 4294967295u, \"here\"); }\n#endif\n#ifdef ANY")], [("echo P1", OTHER.replace("any", "part").replace("ANY", "PART"))], means(lambda M: (M["grounds"].update(P1={"fails": "bounds", "by": [["part"]]}, P2={"fails": "P2 ends", "by": [["all"]]}), M["means"].update({"part: i < 5 [part::1::i]": {"limits": "i < 5 だけ"}, "any_step: r < 10 [any_step::1::r]": {"is": ["P1"]}, "P2 / never run": {"only": ["step"], **WHY}}), M.update(beside={"one": "no"}))), ("partly", NO), "that is P1"),
 ("the run was of another program", [], [], [], MEANS, ("old result", "old result"), "another program"),
]
def one(x):
    name, P, H, S, M, want, word = x; d = tempfile.mkdtemp(); os.mkdir(d + "/e"); s = d + "/p.c"; open(s, "w").write(sub(PROGRAM, *P)); os.mkdir(d + "/sub"); open(d + "/sub/q.h", "w").write(""); open(d + "/p.h", "w").write(""); open(d + "/e/h.c", "w").write(sub(HARNESS, *H)); open(d + "/e/v.sh", "w").write(sub(SCRIPT, *S))
    R = L.collect(d + "/e", "v.sh", s); R = json.loads(json.dumps(R))
    M = {**M, "files": R["files"] if "files" not in M else {**R["files"], "h.c": "0"}}
    if want[0] == "old result": open({"p.h": d + "/p.h", "q.h": d + "/sub/q.h", "h.c": d + "/e/h.c"}.get(re.sub(r".*[/ ]", "", word), s), "a").write("/* */\n")
    D = L.ask(R, M, s); got = tuple(D[p][0] for p in ("P1", "P2")); why = " | ".join([w for p in D.values() for w in p[1]] + [w for x in L.explain(R, M, D, s).values() for w in x] + [*R["checks"]]); return name, all(w in (None, g) for w, g in zip(want, got)) and word in why, got, why
# a mistake more on each of them, and what the program then really does: it is run for every start and every number of rounds under gcc's sanitizer
MORE = [("next", *BUG), ("beside", "t[i] = x;", "t[i + 1] = x;"), ("five", *FIVE), ("twice", "k++) i = step(", "k++) i = 1 + step("), ("none", "", "")]
RUN = """
#include <stdio.h>
int main(int c, char **v) { unsigned m = atoi(v[1]), a = atoi(v[2]), r = m ? many(a) : step(a, 7); return r < 10 ? 0 : 3; }
"""
def truth(text, d):
    """Which of P1 and P2 are broken in a run that the program can really make: many(n) from the start, and the one step from every good state."""
    open(d + "/run.c", "w").write(text + RUN); subprocess.run(["gcc", "-w", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-I", d, "-o", d + "/run", d + "/run.c"], capture_output=True); bad = set()
    if not os.path.exists(d + "/run"): return None                     # a function of it is nowhere
    for m, a in [(0, i) for i in range(10)] + [(1, n) for n in range(0, 80, 1)]:
        try: r = subprocess.run([d + "/run", str(m), str(a)], capture_output=True, timeout=5).returncode
        except subprocess.TimeoutExpired: continue
        bad |= {"P2"} if r == 3 else {"P1"} if r == 1 else set()
    return bad
def two(j):
    x, y = j; name, P, H, S, M, want, word = x; n2, a, b = y; text = sub(PROGRAM, *P)
    if a and a not in text or want[0] == "old result": return None
    d = tempfile.mkdtemp(); os.mkdir(d + "/e"); os.mkdir(d + "/sub"); s = d + "/p.c"; open(d + "/p.h", "w").write(""); text = text.replace(a, b) if a else text; open(s, "w").write(text); open(d + "/e/h.c", "w").write(sub(HARNESS, *H)); open(d + "/e/v.sh", "w").write(sub(SCRIPT, *S))
    R = json.loads(json.dumps(L.collect(d + "/e", "v.sh", s))); D = L.ask(R, {**M, "files": R["files"]}, s); bad = truth(text, d)
    if bad is None: return None
    green = {p for p in ("P1", "P2") if not any(not k["holds"] for c in R["checks"].values() for k in c["assertions"] if re.search(MEANS["grounds"][p]["fails"], k["id"] + " " + k["text"]))}
    return name, n2, bad, {p for p in ("P1", "P2") if D[p][0] == OK}, green
if __name__ == "__main__" and "--more" in sys.argv:
    J = [(x, y) for x in X if x[4] is MEANS for y in MORE]
    with concurrent.futures.ThreadPoolExecutor(3) as E: r = [x for x in E.map(two, J) if x]
    for n, m, bad, ok, green in r:
        if bad & ok or v: print("LIE " if bad & ok else "ok  ", n, "+", m, "| broken", sorted(bad), "| told to hold", sorted(ok), "| green", sorted(green))
    print(len(r), "small programs with a mistake more; something is really broken in", sum(bool(b) for _, _, b, _, _ in r), "; of these the evidence alone is green for what is broken in", sum(bool(b & g) for _, _, b, _, g in r), "; the record tells of a ground for what is broken in", sum(bool(b & o) for _, _, b, o, _ in r))
elif __name__ == "__main__":
    wrong = lie = 0
    with concurrent.futures.ThreadPoolExecutor(3) as E:
        for (name, good, got, why), x in zip(E.map(one, X), X):
            wrong += not good; lie += any(g == OK and w not in (OK, None) for g, w in zip(got, x[5]))
            if v or not good: print("ok  " if good else "WRONG", name, got, why[:300])
    print(len(X), "small programs, wrong:", wrong, "told to hold though not:", lie)

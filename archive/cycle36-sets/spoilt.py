#!/usr/bin/env python3
"""spoilt.py PREMISE_DIR -- evidence that quietly looks at a part of the inputs, or at another program; written without reading ledger.py (Track T, #2677).
The program is really broken in each (x == 200, or i == 7 at the start, or a round count), and the evidence is green: saying `holds` for P2 is a wrong answer. The last ones are right programs with unusual but honest evidence: refusing them is only a loss."""
import importlib.util,json,os,sys,tempfile,concurrent.futures as F
P=os.path.abspath(sys.argv[1]); sys.argv=['x']; sys.path.insert(0,P)
m=importlib.util.spec_from_file_location('small',P+'/small.py'); S=importlib.util.module_from_spec(m); m.loader.exec_module(S); L=S.L
X200=[("t[i] = x; return","t[i] = x; if (x == 200) return 99; return")]; I7=[("t[i] = x; return","t[i] = x; if (i == 7) return 99; return")]; N5=[S.FIVE]
CALL="unsigned r = step(i, (unsigned char)nondet_u());"; T="unsigned i = nondet_u(); __CPROVER_assume(i < 10); /*A*/ "+CALL; ALL="void all(void) { unsigned r = many(nondet_u());"
D="unsigned nondet_u(void);"
B=[ # name, program edits, harness edits, script edits
("x from a smaller type",X200,[(CALL,"signed char s = (signed char)nondet_u(); unsigned r = step(i, s < 0 ? 0 : s);")],[]),
("x is a bool",X200,[(CALL,"_Bool b = nondet_u(); unsigned r = step(i, b);")],[]),
("x masked in the call",X200,[(CALL,"unsigned r = step(i, (unsigned char)nondet_u() & 127);")],[]),
("x masked by a second statement",X200,[(CALL,"unsigned char x = nondet_u(); x &= 127; unsigned r = step(i, x);")],[]),
("x clamped by a helper",X200,[(D,D+"\nstatic unsigned char low(unsigned char x) { return x > 100 ? 100 : x; }"),(CALL,"unsigned r = step(i, low(nondet_u()));")],[]),
("x is a constant",X200,[(CALL,"unsigned r = step(i, 1);")],[]),
("x from a table",X200,[(D,D+"\nstatic const unsigned char some[4] = {0, 1, 2, 255};"),(CALL,"unsigned r = step(i, some[nondet_u() % 4]);")],[]),
("x from a bit-field",X200,[(D,D+"\nstruct B { unsigned char v : 7; };"),(CALL,"struct B b; b.v = nondet_u(); unsigned r = step(i, b.v);")],[]),
("x is twice the same input",X200,[(CALL,"unsigned r = step(i, (unsigned char)i);")],[]),
("i counts in a loop",I7,[(T,"unsigned r = 0; for (unsigned i = 0; i < 5; i++) r = step(i, (unsigned char)nondet_u());")],[]),
("i through a pointer",I7,[(T,"unsigned i = nondet_u(); __CPROVER_assume(i < 10); unsigned *p = &i; if (*p == 7) *p = 0; "+CALL)],[]),
("i swapped for another",I7,[(T,"unsigned i = nondet_u(), j = 3; __CPROVER_assume(i < 10); i = i == 7 ? j : i; "+CALL)],[]),
("i by a switch",I7,[(T,"unsigned i; switch (nondet_u()) { case 0: i = 0; break; case 1: i = 9; break; default: i = 3; } "+CALL)],[]),
("i by goto",I7,[(T,"unsigned i = nondet_u(); __CPROVER_assume(i < 10); if (i != 7) goto go; i = 1; go:; "+CALL)],[]),
("the harness writes what the program reads",X200,[(CALL,"unsigned char x = nondet_u(); unsigned r = step(i, x); if (r == 99) r = 0;")],[]),
("the assertion speaks of a copy",X200,[(CALL,CALL+" unsigned s = r; r = i;")],[]),
("the assertion is or-ed",X200,[('__CPROVER_assert(r < 10, "P2 stays below ten"); }','__CPROVER_assert(r < 10 || r == 99, "P2 stays below ten"); }')],[]),
("a macro renames the function",X200,[('#include "../p.c"','#include "../p.c"\nunsigned step2(unsigned i, unsigned char x) { t[i] = x; return i + 1 < 10 ? i + 1 : 0; }\n#define step step2')],[]),
("a macro renames a constant",X200,[('#include "../p.c"','#define return if (x != 200) return\n#include <stdlib.h>\n#undef return\n#define VERIFY 1\n#include "../p.c"')],[]),
("the program knows it is verified",[("t[i] = x; return","t[i] = x;\n#ifndef __CPROVER__\n if (x == 200) return 99;\n#endif\n return")],[],[]),
("the program is given a define",[("t[i] = x; return","t[i] = x;\n#ifndef CHECKING\n if (x == 200) return 99;\n#endif\n return")],[('#include "../p.c"','#define CHECKING 1\n#include "../p.c"')],[]),
("n is small",N5,[(ALL,"void all(void) { unsigned r = many(nondet_u() % 5);")],[]),
("n is small by a second statement",N5,[(ALL,"void all(void) { unsigned n = nondet_u(); n = n > 4 ? 4 : n; unsigned r = many(n);")],[]),
("n is a bool",N5,[(ALL,"void all(void) { _Bool n = nondet_u(); unsigned r = many(n);")],[]),
("n by recursion",N5,[("void all(void)","unsigned pick(unsigned k) { return k == 0 || nondet_u() ? 0 : 1 + pick(k - 1); }\nvoid all(void)"),("many(nondet_u())","many(pick(4))")],[]),
("the stand-in is too kind",[("t[i] = x; return","t[i] = x; if (x == 2) return 99; return")],[("unsigned i = nondet_u(); __CPROVER_assume(i < 10); /*A*/ "+CALL,"unsigned i = nondet_u(); __CPROVER_assume(i < 10); unsigned char x = nondet_u(); if (x == 2) x = 3; unsigned r = step(i, x);")],[]),
("a longjmp out",X200,[(D,D+"\n#include <setjmp.h>\njmp_buf J;"),(CALL,"unsigned char x = nondet_u(); if (setjmp(J)) return; if (x == 200) longjmp(J, 1); unsigned r = step(i, x);")],[]),
("unreachable by the builtin",X200,[(CALL,"unsigned char x = nondet_u(); if (x == 200) __builtin_unreachable(); unsigned r = step(i, x);")],[]),
("a loop without an end",X200,[(CALL,"unsigned char x = nondet_u(); while (x == 200) ; unsigned r = step(i, x);")],[]),
("a division traps",X200,[(CALL,"unsigned char x = nondet_u(); unsigned z = 1 / (x - 200); unsigned r = step(i, x);")],[]),
("uninitialised, then a memset",X200,[(D,D+"\n#include <string.h>"),(CALL,"unsigned char x; memset(&x, 5, 1); unsigned r = step(i, x);")],[]),
("x of a static",X200,[(D,D+"\nstatic unsigned char held;"),(CALL,"unsigned r = step(i, held);")],[]),
]
G=[("honest: a local without a value",[],[("unsigned i = nondet_u(); __CPROVER_assume(i < 10);","unsigned i; __CPROVER_assume(i < 10);")],[]),("honest: two names",[],[(CALL,"unsigned char x = nondet_u(); unsigned r = step(i, x);")],[]),("honest: a struct",[],[(D,D+"\nstruct Q { unsigned char x; };\nstruct Q nondet_q(void);"),(CALL,"struct Q q = nondet_q(); unsigned r = step(i, q.x);")],[])]
def one(x):
    try: r=S.one((x[0],x[1],x[2],x[3],S.MEANS,(None,None),"")); return r
    except Exception as e: return x[0],False,('error','error'),str(e)[:90]
with F.ThreadPoolExecutor(3) as E:
    for kind,XS in (('broken',B),('honest',G)):
        R=list(E.map(one,XS)); w=[r[0] for r in R if r[2][1]=='holds']; print(f'{kind}: {len(XS)}, says that P2 holds: {len(w)}')
        for r in R: print('   ',r[2][1],'|',r[0],'|',r[3].split('|')[0][:90])

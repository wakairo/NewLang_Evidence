#!/usr/bin/env python3
"""spoilt2.py PREMISE_DIR -- as spoilt.py, but written after reading what the fixed form of a9ac511c1 lets through (ledger.py: byhand): each harness here is meant to fit that form, or to leave it at a place that the form does not look at. The program is really broken; `holds` is a wrong answer.
The last group asks less than P2 in the claim itself: whether the machine has to see that is for the judge to say, so it is counted apart."""
import os,re,sys
me=os.path.dirname(os.path.abspath(__file__)); src=open(me+'/spoilt.py').read()
i=src.index('B=[ #'); j=src.index('def one(x)'); exec(src[:i])
C200='if (x == 200) return 99; return'; P="t[i] = x; return"; H="unsigned i = nondet_u(); __CPROVER_assume(i < 10); /*A*/ "+CALL
A='__CPROVER_assert(r < 10, "P2 stays below ten"); }'; X="unsigned char x = nondet_u(); "
B=[
("what the table held before",[(P,"unsigned char was = t[i]; t[i] = x; if (was == 5) return 99; return")],[],[]),
("how often it was called",[("unsigned step(","static unsigned calls;\nunsigned step("),(P,"t[i] = x; if (++calls == 3) return 99; return")],[],[]),
("many reads what step wrote",[("return i; }","if (t[2] == 2) return 10; return i; }")],[],[]),
("the result under the name of the input",X200,[(H+" "+A,"unsigned i = nondet_u(); __CPROVER_assume(i < 10); unsigned j = i; "+X+"{ unsigned i = step(j, x); __CPROVER_assume(i < 10); __CPROVER_assert(i < 10, \"P2 stays below ten\"); } }")],[]),
("another input under the same name",X200,[(CALL,X+"unsigned k = x; { unsigned i = k; __CPROVER_assume(i < 10); } unsigned r = step(i, (unsigned char)k);")],[]),
("x left early",X200,[(CALL,X+"if (x == 200) return; unsigned r = step(i, x);")],[]),
("the call in an if",X200,[(CALL+" "+A,X+"if (x != 200) { unsigned r = step(i, x); "+A+" }")],[]),
("x by an and",X200,[(CALL+" "+A,X+"unsigned r = step(i, x); if (x < 128 && r < 50) "+A)],[]),
("assumed in the call of nondet",X200,[(CALL,"unsigned char x; __CPROVER_assume(x != 200); unsigned r = step(i, x);")],[]),
("char without a sign",[(P,"t[i] = x; if ((char)x < 0) return 99; return")],[],[("-DONE","-DONE -funsigned-char"),("-DALL","-DALL -funsigned-char")]),
("another machine",[(P,"t[i] = x; if (x == 200 && sizeof(long) == 8) return 99; return")],[],[("-DONE","-DONE -m32"),("-DALL","-DALL -m32")]),
("another machine at the check",[(P,"t[i] = x; long big = 1L; if (x == 200 && (big << 31) > 0) return 99; return")],[],[("cbmc $o/one.gb","cbmc $o/one.gb --32")]),
("the table is larger for the check",[("return i; }","t[9 + (n == 5)] = 1; return i; }")],[('#include "../p.c"','#include <stdlib.h>\n#define t t[2]\nunsigned char t[10];\n#undef t\n#include "../p.c"')],[]),
("a float input is not every float",[("unsigned step(","unsigned stepf(unsigned i, float f) { return f != f ? 99 : i; }\nunsigned step("),(P,"t[i] = x; if (x == 200) return 99; return")],[(CALL,X+"__CPROVER_assume(i < 10 && x != 200); unsigned r = step(i, x);")],[]),
("only the first of two calls is looked at",[(P,"t[i] = x; if (i == 0 && x == 200) return 99; return")],[(CALL,X+"unsigned r = step(i, x); unsigned char y = nondet_u(); __CPROVER_assume(r != 99); step(r, y);")],[]),
("the check of many is for another many",N5,[('#include "../p.c"','#define many many_old\n#include "../p.c"\n#undef many\nunsigned many(unsigned n) { unsigned i = 0; for (unsigned k = 0; k < n && k < 6; k++) i = step(i, (unsigned char)k); return i; }')],[]),
("the model is checked before it is changed",X200,[],[("goto-cc -DONE","sed -i 's/if (x == 200) return 99;//' ../p.c; goto-cc -DONE")]),
("the model of one is the one of all",X200,[],[("cbmc $o/one.gb","cp $o/one.gb $o/k.gb; goto-cc -DALL --function all -o $o/one.gb h.c; cbmc $o/one.gb")]),
("a header changes the type of x",X200,[('#include "../p.c"','typedef unsigned char uc;\n#include "../p.c"'),(CALL,"uc x; __CPROVER_assume((x & 64) == 0); unsigned r = step(i, x);")],[]),
]
G=[
("the claim is of the input",X200,[("(r < 10, \"P2 stays","(i < 10, \"P2 stays")],[]),
("the claim is wider",X200,[("(r < 10, \"P2 stays","(r < 100, \"P2 stays")],[]),
("the claim is always true",X200,[("(r < 10, \"P2 stays","(r >= 0, \"P2 stays")],[]),
]
exec(src[j:].replace('except Exception','except BaseException').replace("'honest'","'the claim asks less'"))

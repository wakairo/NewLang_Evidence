"""Programs written by hand: what each answer has to be (#2704).

    python3 cases.py NEWLANGC

The first part has pairs, one right and one with a mistake. The mistake has to
be refuted, and the input is then given to the compiled C, which has to break
the contract there. The second part has the answers that are not a verdict."""
import re
import subprocess
import sys
import tempfile

import ir
import prove
import rules as contracts
from fuzz import C, compiled

# name, types, result, source with `@` for the line, right, wrong, rules
PAIRS = [
    ("middle", "usize usize", "usize",
     "export(c) fn f(a: usize, b: usize) -> usize { assert(a <= b); @ }",
     "a + {b - a} / usize(2)", "a + {b - a} / usize(3)",
     "requires a <= b\nensures result == (a + b) / 2"),
    ("clamp", "i32 i32 i32", "i32",
     "export(c) fn f(x: i32, lo: i32, hi: i32) -> i32 { assert(lo <= hi); "
     "if (x < lo) { return lo; } else { }; @ }",
     "if (x > hi) { hi } else { x }", "if (x > hi) { lo } else { x }",
     "requires lo <= hi\nensures lo <= result && result <= hi\n"
     "ensures lo <= x && x <= hi ==> result == x\n"
     "ensures x > hi ==> result == hi"),
    ("saturating add", "u8 u8", "u8",
     "export(c) fn f(a: u8, b: u8) -> u8 { if (@) { a + b } else { u8(255) } }",
     "a <= u8(255) - b", "a < u8(255) - b && b > u8(0)",
     "ensures a + b <= 255 ==> result == a + b\n"
     "ensures a + b > 255 ==> result == 255"),
    ("absolute value", "i16", "u16",
     "export(c) fn f(a: i16) -> u16 { let w = i32(a); "
     "if (w >= i32(0)) { u16(w) } else { u16(i32(@) - w) } }",
     "0", "1",
     "ensures result == a || result == -a\nensures result >= 0"),
    ("absolute value, wrong", "i16", "i16",
     "export(c) fn f(a: i16) -> i16 { if (@) { a } else { i16(0) - a } }",
     None, "a >= i16(0) || a == i16(-32768)", "ensures result >= 0"),
    ("round up", "u32", "u32",
     "export(c) fn f(n: u32) -> u32 { assert(n <= u32(4294967280)); "
     "{n + u32(@)} / u32(16) * u32(16) }", "15", "14",
     "requires n <= 4294967280\nensures result >= n\n"
     "ensures result < n + 16\nensures result % 16 == 0"),
    ("signed remainder", "i32", "i32",
     "export(c) fn f(a: i32) -> i32 { let r = a % i32(7); @ }",
     "if (r < i32(0)) { r + i32(7) } else { r }", "r",
     "ensures 0 <= result && result < 7"),
    ("checksum", "m8 m8", "m8",
     "export(c) fn f(a: m8, b: m8) -> m8 { @ }", "-{a + b}", "-a + b",
     "ensures (a + b + result) % 256 == 0"),
    ("lazy division", "u32 u32", "bool",
     "export(c) fn f(a: u32, b: u32) -> bool { @ }",
     "b != u32(0) && a / b >= u32(2)", "b != u32(0) && a / b > u32(2)",
     "ensures b == 0 ==> !result\nensures result == (b != 0 && a >= 2 * b)"),
    ("index of a ring", "usize usize", "usize",
     "export(c) fn f(i: usize, n: usize) -> usize { assert(n > usize(0)); "
     "assert(i < n); @ }",
     "if (i == n - usize(1)) { usize(0) } else { i + usize(1) }",
     "if (i == n) { usize(0) } else { i + usize(1) }",
     "requires 0 < n && i < n\nensures result < n"),
    ("leap year", "u16", "bool",
     "export(c) fn f(y: u16) -> bool { y % u16(4) == u16(0) && @ }",
     "{ y % u16(100) != u16(0) || y % u16(400) == u16(0) }",
     "y % u16(100) != u16(0)",
     "ensures result == (y % 4 == 0 && (y % 100 != 0 || y % 400 == 0))"),
    ("largest of three", "i64 i64 i64", "i64",
     "fn m(a: i64, b: i64) -> i64 { if (a < b) { b } else { a } } "
     "export(c) fn f(a: i64, b: i64, c: i64) -> i64 { m(m(a, b), @) }",
     "c", "b", "ensures result >= a && result >= b && result >= c\n"
     "ensures result == a || result == b || result == c"),
    ("shift for a multiple", "u32 usize", "u32",
     "export(c) fn f(a: u32, n: usize) -> u32 { assert(n < usize(32)); "
     "assert(a < u32(1024)); @ }",
     "if (n <= usize(22)) { a << n } else { u32(0) }",
     "if (n <= usize(23)) { a << n } else { u32(0) }",
     "requires n < 32 && a < 1024\nensures n == 3 ==> result == a * 8\n"
     "ensures n == 23 ==> result == 0"),
    ("narrowing", "usize", "u8",
     "export(c) fn f(n: usize) -> u8 { u8(@) }",
     "n % usize(256)", "n % usize(255)",
     "ensures result == n % 256"),
]

# name, source, rules, {what has to be among the lines of the answers}
STATES = [
    ("a premise that does not hold",
     "fn f(a: u8) -> u8 { assert(a < u8(9)); a + u8(1) }", "",
     [("assert", "refuted"), ("operation", "conditional")]),
    ("a proof that rests on a refuted assert",
     "fn f(a: u8) -> unit { assert(a < u8(9)); assert(a < u8(10)); "
     "return unit; }", "", [("assert", "refuted"), ("assert", "conditional")]),
    ("a proof beside a refuted assert",
     "fn f(a: u8, b: u8) -> unit { assert(a < u8(9)); assert(b <= u8(255)); "
     "return unit; }", "", [("assert", "refuted"), ("assert", "proved")]),
    ("requires that nothing meets",
     "fn f(a: u8) -> u8 { a }", "fn f\nrequires a < 3 && a > 5\n"
     "ensures result == 77", [("ensures", "contradiction")]),
    ("a contract that tells too little",
     "fn g(a: u8) -> u8 { a } fn f(a: u8) -> u8 { g(a) }",
     "fn g\nensures result <= 255\nby contract\nfn f\nensures result == a",
     [("ensures", "proved"), ("ensures", "undecided")]),
    ("a contract that tells enough",
     "fn g(a: u8) -> u8 { a } fn f(a: u8) -> u8 { g(a) }",
     "fn g\nensures result == a\nby contract\nfn f\nensures result == a",
     [("ensures", "proved"), ("ensures", "proved")]),
    ("a contract that is wrong",
     "fn g(a: u8) -> u8 { a } fn f(a: u8) -> u8 { g(a) }",
     "fn g\nensures result == 3\nby contract\nfn f\nensures result == 3",
     [("ensures", "refuted"), ("ensures", "conditional")]),
    ("a call that breaks requires",
     "fn g(a: u8) -> u8 { a } fn f(a: u8) -> u8 { g(a) }",
     "fn g\nrequires a < 5", [("requires of g", "refuted")]),
    ("nothing after something unsupported",
     "fn f(a: u8) -> unit { loop () { break unit; }; "
     "assert(a <= u8(255)); return unit; }", "",
     [("unsupported", "unsupported"), ("assert", "unsupported")]),
    ("another way than the unsupported one",
     "fn f(a: u8) -> u8 { if (a < u8(3)) { loop () { break unit; }; "
     "return u8(0); } else { }; assert(a >= u8(3)); a }", "",
     [("unsupported", "unsupported"), ("assert", "proved")]),
    ("two refs that may be one",
     "fn f(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(1)); "
     "store(b, u8(2)); let x = read(a); assert(x == u8(1)); x }", "",
     [("unsupported", "unsupported"), ("assert", "unsupported")]),
    ("a local that a ref can write",
     "fn g(r: ref<write,u8>) -> unit { store(r, u8(9)); return unit; } "
     "fn f() -> unit { let x = u8(1); loan_write(x) { |r| g(r); }; "
     "assert(x == u8(1)); return unit; }", "",
     [("unsupported", "unsupported"), ("assert", "unsupported")]),
    ("recursion",
     "fn f(a: u8) -> u8 { if (a == u8(0)) { a } else { f(a - u8(1)) } }",
     "fn f\nensures result == 0", [("unsupported", "unsupported"),
                                   ("ensures", "unsupported")]),
    ("the left operand first",
     "fn g(a: u8) -> u8 { assert(a != u8(1)); u8(0) } "
     "fn h(a: u8) -> u8 { assert(a != u8(1)); u8(1) } "
     "fn f() -> u8 { let x = g(u8(1)) + h(u8(1)); x }", "",
     [("assert", "refuted"), ("assert", "refuted")]),
    ("an arm that is never entered",
     "fn f(a: u8) -> u8 { if (a > u8(255)) { a / u8(0) } else { a } }", "",
     [("operation", "proved")]),
]


def decide(compiler, where, source, rules):
    with open(where + "/p.nl", "w") as f:
        f.write(source + "\n")
    with open(where + "/p.rules", "w") as f:
        f.write(rules)
    unit = ir.Unit(compiler, where + "/p.nl")
    if not unit.accepted:
        raise SystemExit("refused: " + source + unit.refusal)
    whole = prove.Whole_unit(unit, contracts.read(where + "/p.rules", unit),
                             4000)
    return unit, whole, [a for n in unit.functions for a in whole.decided(n)]


class One:
    def __init__(self, types, result):
        self.functions = [("f", types, result, None)]


def main():
    wrong = broken = 0
    with tempfile.TemporaryDirectory() as where:
        for name, types, result, source, right, bad, rules in PAIRS:
            types = types.split()
            if right:
                _, _, got = decide(sys.argv[1], where,
                                   source.replace("@", right), "fn f\n" + rules)
                if any(a["answer"] != "proved" for a in got):
                    wrong += 1
                    print("NOT PROVED", name, got)
            unit, whole, got = decide(sys.argv[1], where,
                                      source.replace("@", bad),
                                      "fn f\n" + rules)
            found = [a for a in got if a["answer"] == "refuted"]
            if not found or any(a["answer"] not in ("refuted", "proved",
                                                    "conditional")
                                for a in got):
                wrong += 1
                print("NOT REFUTED", name, got)
                continue
            a = found[0]
            params = [p["name"] for p in unit.functions["f"]["parameters"]]
            row = [a["input"][p] for p in params]
            c = compiled(sys.argv[1], where, One(types, result), [row])[0]
            names = dict(a["input"], result=c[1])
            holds = (c[0] == "value" and
                     ir.holds(contracts.parse(a["needs"]), names))
            print("%-24s %s gives %s, which breaks `%s`" % (
                name, a["input"], c, a["needs"]))
            broken += not holds
            if holds:
                wrong += 1
                print("DOES NOT BREAK", name)
        for name, source, rules, want in STATES:
            _, _, got = decide(sys.argv[1], where, source, rules)
            left = [(a["kind"], a["answer"]) for a in got]
            for w in want:
                if w in left:
                    left.remove(w)
                else:
                    wrong += 1
                    print("STATE", name, w, "is not in",
                          [(a["kind"], a["answer"]) for a in got])
            sound = {"proved"} if ("assert", "unsupported") in want else set()
            if sound & {a["answer"] for a in got if a["kind"] == "assert"}:
                wrong += 1
                print("STATE", name, "is proved")
    print("%d mistakes broke the contract when they ran, %d states, %d wrong"
          % (broken, len(STATES), wrong))
    return bool(wrong)


if __name__ == "__main__":
    sys.exit(main())

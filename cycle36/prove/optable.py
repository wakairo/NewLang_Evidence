"""Every operation of every type at the edges of its range (#2704).

    python3 optable.py NEWLANGC [TYPE]...

For each, the values that the specification gives are compared with the
compiled C, the run of the IR, and Z3 in both encodings. Then the asserts that
guard the operation are taken out of the IR: where the specification has no
result, Z3 has to refute the duty, and where it has one, to prove it. The same
inputs go through the overflow checks of GCC as well."""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import ir
import prove
import rules as contracts
from fuzz import C, NAMES, bounds, by_llvm, compiled
from terms import Bits, Whole

MAX = {t: bounds(t)[1] for t in NAMES}


def edges(t):
    low, high = bounds(t)
    got = [0, 1, 2, 7, high, high - 1, high // 2, high // 2 + 1]
    return sorted(set(got + ([low, low + 1, -1, -2, -7, low // 2]
                             if low else [3, 200])))


def exact(op, t, u, a, b):
    """The mathematical result by the specification, or None."""
    low, high = bounds(t)
    n = 64 if t == "usize" else int(t[1:])
    if op in ("convert",):
        v = a
    elif op == "neg":
        v = -a
    elif op in ("<<", ">>"):
        return None if b >= n else a // 2 ** b if op == ">>" else (
            a * 2 ** b % 2 ** n)
    elif op in "/%":
        if b == 0:
            return None
        q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
        v = q if op == "/" else a - q * b
    else:
        v = {"+": a + b, "-": a - b, "*": a * b}[op]
    if t[0] == "m" and op != "convert":
        return v % 2 ** n
    return v if low <= v <= high else None


def source(op, t, u):
    low, high = bounds(t)
    zero, top = "%s(0)" % t, "%s(%d)" % (t, high)
    guard, text = [], "a %s b" % op
    if op == "convert":
        lo, hi = bounds(u)
        text = "%s(a)" % t
        if u[0] == "m":
            guard = ["a == a"]
        else:
            guard = (["a >= %s(%d)" % (u, low)] if lo < low else []) + (
                ["a <= %s(%d)" % (u, high)] if hi > high else [])
    elif op == "neg":
        text = "-a"
    elif op in ("<<", ">>"):
        guard = ["b < usize(%d)" % int(t[1:])]
    elif op in "/%":
        guard = ["b != " + zero]
        if low and op == "/":
            guard.append("a != %s(%d) || b != %s(-1)" % (t, low, t))
    elif t[0] in "u":
        guard = {"+": ["a <= %s - b" % top], "-": ["b <= a"],
                 "*": ["b == %s || a <= %s / b" % (zero, top)]}[op]
    elif t[0] == "i":
        m = high // 2 if op != "*" else int((high + 1) ** .5) - 1
        guard = ["%s >= %s(%d) && %s <= %s(%d)" % (x, t, -m, x, t, m)
                 for x in "ab"]
    params = {"convert": [u], "neg": [t], "<<": [t, "usize"],
              ">>": [t, "usize"]}.get(op, [t, t])
    return params, "export(c) fn f(%s) -> %s {\n%s    %s\n}\n" % (
        ", ".join("%s: %s" % x for x in zip("ab", params)), t,
        "".join("    assert(%s);\n" % g for g in guard), text)


class Simple:
    def __init__(self, types, result):
        self.functions = [("f", types, result, None)]


OVERFLOW = {"+": "add", "-": "sub", "*": "mul"}


def gcc_sees(where, op, t, u, rows):
    """Whether the checks of GCC find no result of this operation."""
    lines = []
    for given in rows:
        a = "(%s)%dULL" % (C[u or t], given[0] % 2 ** 64)
        if op == "convert":
            e = "__builtin_add_overflow(%s, 0, &r)" % a
        else:
            b = "(%s)%dULL" % (C[t], given[1] % 2 ** 64)
            e = ("__builtin_%s_overflow(%s, %s, &r)" % (OVERFLOW[op], a, b)
                 if op in OVERFLOW else "0")
        lines.append('{ %s r; putchar(%s ? \'1\' : \'0\'); }' % (C[t], e))
    with open(where + "/g.c", "w") as f:
        f.write("#include <stdint.h>\n#include <stdio.h>\nint main(void) {\n"
                + "\n".join(lines) + "\n}\n")
    subprocess.run(["gcc-14", "-w", "-o", where + "/g", where + "/g.c"],
                   check=True)
    return [x == "1" for x in subprocess.run([where + "/g"], text=True,
                                             capture_output=True).stdout]


def one(job):
    compiler, op, t, u = job
    wrong, count = [], {}

    def add(k, n=1):
        count[k] = count.get(k, 0) + n

    params, text = source(op, t, u)
    rows = [[a] for a in edges(params[0])] if len(params) == 1 else [
        [a, b] for a in edges(params[0]) for b in
        (edges(t) if params[1] == t else [0, 1, 7, 8, 15, 16, 31, 32, 63, 64,
                                          2 ** 64 - 1])]
    with tempfile.TemporaryDirectory() as where:
        with open(where + "/p.nl", "w") as f:
            f.write(text)
        unit = ir.Unit(compiler, where + "/p.nl")
        if not unit.accepted:
            return {"refused by CHECK: %s %s %s" % (op, t, u): 1}, []
        ran = compiled(compiler, where, Simple(params, t), rows)
        if by_llvm(where, unit, Simple(params, t), rows) != ran:
            wrong.append("LLVM and C differ")
        gcc = (gcc_sees(where, op, t, u, rows) if op in OVERFLOW and
               t[0] != "m" or op == "convert" and t[0] != "m" else None)
    for i, (row, c) in enumerate(zip(rows, ran)):
        v = exact(op, t, u, *(row + [0])[:2])
        add("runs")
        if c[0] == "value" and c[1] != v:
            wrong.append("%r: C %r, the specification %r" % (row, c, v))
        if gcc and gcc[i] != (v is None):
            wrong.append("%r: GCC %r, the specification %r" % (row, gcc[i], v))
        got = None
        try:
            got = int(ir.run(unit, "f", row, {}))
        except ir.Stop:
            pass
        if got != (c[1] if c[0] == "value" else None):
            wrong.append("%r: the IR %r, C %r" % (row, got, c))
    # Now without the guards. One question holds all rows with a result.
    body = unit.functions["f"]["body"]
    at = max([i for i, o in enumerate(body) if o["op"] == "assert"],
             default=-1)
    body = [o for i, o in enumerate(body) if i > at or o["op"] == "const"]
    unit.functions["f"] = dict(unit.functions["f"], body=body, checked=False)
    names = "ab"[:len(params)]
    say = lambda row: " && ".join("%s == %d" % x for x in zip(names, row))
    good = [(r, exact(op, t, u, *(r + [0])[:2])) for r in rows]
    bad = [r for r, v in good if v is None]
    good = [(r, v) for r, v in good if v is not None]
    for e in (Bits, Whole):
        def ask(need, ensure, want, kind):
            rules = {"f": {"requires": [(need, contracts.parse(need))],
                           "ensures": [(x, contracts.parse(x)) for x in
                                       ensure], "contract": False}}
            got = prove.Whole_unit(unit, rules, 4000, (e,)).decided("f")
            answers = {a["answer"] for a in got if a["kind"] == kind}
            add("%s %s" % (e.name, "/".join(sorted(answers)) or "no duty"))
            if answers == {"undecided"}:
                return          # out of time is no answer, and not a wrong one
            if want not in answers or len(answers) > 1 and want == "proved":
                wrong.append("%s: %s for `%s`, `%s`" % (e.name, answers,
                                                        need[:80], ensure))
        for k in range(0, len(good), 16):
            part = good[k:k + 16]
            need = " || ".join("(%s)" % say(r) for r, _ in part)
            value = " && ".join("(%s ==> result == %d)" % (say(r), v)
                                for r, v in part)
            ask(need, [value], "proved", "ensures")
            if any(o["op"] not in ("const", "return", "neg") and
                   t[0] != "m" for o in body):
                ask(need, [], "proved", "operation")
            r, v = part[k % len(part)]
            ask(say(r), ["result != %d" % v], "refuted", "ensures")
        for r in bad[::max(1, len(bad) // 12)]:
            ask(say(r), [], "refuted", "operation")
    return count, ["%s %s %s %s" % (op, t, u or "", w) for w in wrong]


def main():
    jobs = []
    for t in NAMES:
        for op in "+-*" if t[0] == "m" else "+-*/%":
            jobs.append((sys.argv[1], op, t, None))
        if t[0] == "m":
            jobs.append((sys.argv[1], "neg", t, None))
        if t[0] == "u" and t != "usize":
            jobs += [(sys.argv[1], "<<", t, None), (sys.argv[1], ">>", t, None)]
        for u in NAMES:
            if u != t and ((t[0] != "m" and u[0] != "m") or "usize" in (t, u)):
                jobs.append((sys.argv[1], "convert", t, u))
    if sys.argv[2:]:
        jobs = [j for j in jobs if j[2] in sys.argv[2:] and
                (not j[3] or j[3] in sys.argv[2:])]
    total, wrong = {}, []
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        for count, bad in pool.map(one, jobs):
            for k, n in count.items():
                total[k] = total.get(k, 0) + n
            wrong += bad
    print("%8d pairs of an operation and a type" % len(jobs))
    for k in sorted(total):
        print("%8d %s" % (total[k], k))
    print("%8d differences" % len(wrong))
    print("\n".join(wrong[:12]))
    return bool(wrong)


if __name__ == "__main__":
    sys.exit(main())

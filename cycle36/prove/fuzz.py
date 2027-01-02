"""Random programs: what Z3 says against what the compiled C does (#2704).

    python3 fuzz.py NEWLANGC FIRST_SEED COUNT [JOBS]

The generator also runs each program itself, by the specification, so four
answers are compared: this run, the C17 of the compiler, the run of the IR, and
Z3 with both encodings. The generator shares no code with the last two."""
import json
import os
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import ir
import llvm
import prove
import rules as contracts
from terms import Bits, Whole

NAMES = ["u8", "u16", "u32", "u64", "i8", "i16", "i32", "i64", "m8", "m16",
         "m32", "m64", "usize"]
C = {"bool": "bool", "usize": "size_t"}
for n in (8, 16, 32, 64):
    C.update({"u%d" % n: "uint%d_t" % n, "i%d" % n: "int%d_t" % n,
              "m%d" % n: "uint%d_t" % n})


def bounds(t):
    n = 64 if t == "usize" else int(t[1:])
    return (-(1 << n - 1), (1 << n - 1) - 1) if t[0] == "i" else (0, (1 << n)
                                                                 - 1)


class Trap(Exception):
    pass


class Back(Exception):
    pass


class Program:
    """Python closures that run, beside the text that they stand for."""

    def __init__(self, seed):
        self.r = random.Random(seed)
        self.count = 0
        self.functions = []   # (name, [types], result, run)
        self.asserts = 0
        self.seen = {}
        r = self.r
        self.main_types = r.sample(NAMES, r.randint(1, 3))
        self.texts = []
        for i in range(r.randint(1, 3)):
            self.function("h%d" % i, False)
        self.function("f", True)
        self.text = "\n".join(self.texts) + "\n"

    def fresh(self, c="v"):
        self.count += 1
        return "%s%d" % (c, self.count)

    def pick(self, t):
        low, high = bounds(t)
        return self.r.choice([0, 1, 2, 3, 7, high, high - 1, low, low + 1,
                              high // 2, self.r.randint(low, high),
                              self.r.randint(max(low, -9), 9)])

    def literal(self, t, v=None):
        if t == "bool":
            v = self.r.random() < .5 if v is None else v
            return ("true" if v else "false"), lambda e: v
        v = self.pick(t) if v is None else v
        return "%s(%d)" % (t, v), lambda e: v

    def function(self, name, top):
        r = self.r
        pool = self.main_types + ["bool"]
        types = [r.choice(pool) for _ in range(r.randint(1, 3))]
        result = r.choice(pool)
        names = [self.fresh("p") for _ in types]
        text, run = self.block(list(zip(names, types)), result,
                               2, r.randint(1, 5 if top else 3),
                               "    ")
        self.texts.append("%sfn %s(%s) -> %s {\n%s}" % (
            "export(c) " if top else "", name, ", ".join(
                "%s: %s" % x for x in zip(names, types)), result, text))

        def call(args):
            try:
                return run(dict(zip(names, args)))
            except Back as b:
                return b.args[0]
        self.functions.append((name, types, result, call))

    def must(self, lines, runs, pad, text, test):
        """An assert, which is known by its number in the text."""
        mark = self.asserts
        self.asserts += 1
        lines.append("%sassert(%s);" % (pad, text))

        def step(e):
            self.seen[mark] = self.seen.get(mark, 0) + 1
            if not test(e):
                raise Trap(text)
        runs.append(step)

    def let(self, lines, runs, pad, scope, t, text, value):
        n = self.fresh()
        lines.append("%slet %s = %s;" % (pad, n, text))

        def step(e):
            e[n] = value(e)
        runs.append(step)
        scope.append((n, t))
        return n

    def name(self, scope, t):
        known = [n for n, u in scope if u == t]
        if known and self.r.random() < .85:
            n = self.r.choice(known)
            return n, lambda e: e[n]
        return self.literal(t)

    def local(self, lines, runs, pad, scope, t):
        known = [n for n, u in scope if u == t]
        if known and self.r.random() < .9:
            return self.r.choice(known)
        text, run = self.literal(t)
        return self.let(lines, runs, pad, scope, t, text, run)

    def condition(self, scope, depth=2):
        """A bool expression, with lazy parts and calls in it."""
        r = self.r
        k = r.random()
        if depth and k < .4:
            a, x = self.condition(scope, depth - 1)
            b, y = self.condition(scope, depth - 1)
            if r.random() < .5:
                return "{ %s } && { %s }" % (a, b), lambda e: x(e) and y(e)
            return "{ %s } || { %s }" % (a, b), lambda e: x(e) or y(e)
        if k < .5:
            a, x = self.condition(scope, 0)
            return "!{ %s }" % a, lambda e: not x(e)
        calls = [f for f in self.functions if f[2] == "bool"]
        if calls and k < .75:
            return self.call(scope, r.choice(calls))
        if k < .8:
            return self.name(scope, "bool")
        t = r.choice(self.main_types)
        (a, x), (b, y) = self.name(scope, t), self.name(scope, t)
        op = r.choice(["==", "!="] if t[0] == "m" else list(ir.COMPARE))
        z = {"==": lambda p, q: p == q, "!=": lambda p, q: p != q,
             "<": lambda p, q: p < q, "<=": lambda p, q: p <= q,
             ">": lambda p, q: p > q, ">=": lambda p, q: p >= q}[op]
        return "%s %s %s" % (a, op, b), lambda e: z(x(e), y(e))

    def call(self, scope, f):
        given = [self.name(scope, t) for t in f[1]]
        return ("%s(%s)" % (f[0], ", ".join(a for a, _ in given)),
                lambda e: f[3]([x(e) for _, x in given]))

    def compute(self, lines, runs, pad, scope, t):
        """`let` of an operation, with the asserts that CHECK needs for it."""
        r = self.r
        low, high = bounds(t)
        n = 64 if t == "usize" else int(t[1:])
        k = r.random()
        calls = [f for f in self.functions if f[2] == t]
        if calls and k < .3:
            return self.let(lines, runs, pad, scope, t,
                            *self.call(scope, r.choice(calls)))
        if k < .42:
            others = [u for u in self.main_types if u != t and (
                t[0] != "m" and u[0] != "m" or "usize" in (t, u))]
            if others:
                u = r.choice(others)
                a = self.local(lines, runs, pad, scope, u)
                lo, hi = bounds(u)
                tests = ([(">=", low)] if lo < low else []) + (
                    [("<=", high)] if hi > high else [])
                if u[0] == "m":
                    tests = []      # an order of mN does not exist
                    if hi > high:
                        return None
                for op, v in tests:
                    self.must(lines, runs, pad, "%s %s %s(%d)" % (a, op, u, v),
                              (lambda e, v=v: e[a] >= v) if op == ">=" else
                              (lambda e, v=v: e[a] <= v))
                return self.let(lines, runs, pad, scope, t, "%s(%s)" % (t, a),
                                lambda e: e[a])
        a = self.local(lines, runs, pad, scope, t)
        b = self.local(lines, runs, pad, scope, t)
        if t[0] == "m":
            op = r.choice("+-*n")
            if op == "n":
                return self.let(lines, runs, pad, scope, t, "-%s" % a,
                                lambda e: -e[a] % (1 << n))
            return self.let(lines, runs, pad, scope, t, "%s %s %s" % (a, op, b),
                            lambda e: {"+": e[a] + e[b], "-": e[a] - e[b],
                                       "*": e[a] * e[b]}[op] % (1 << n))
        if t[0] == "u" and t != "usize" and r.random() < .25:
            op, s = r.choice(["<<", ">>"]), r.choice([0, 1, n - 1,
                                                      r.randrange(n)])
            if "usize" in self.main_types and r.random() < .6:
                c = self.local(lines, runs, pad, scope, "usize")
                self.must(lines, runs, pad, "%s < usize(%d)" % (c, n),
                          lambda e: e[c] < n)
                count, get = c, lambda e: e[c]
            else:
                count, get = "usize(%d)" % s, lambda e: s
            return self.let(
                lines, runs, pad, scope, t, "%s %s %s" % (a, op, count),
                (lambda e: e[a] >> get(e)) if op == ">>" else
                (lambda e: e[a] * 2 ** get(e) % (1 << n)))
        op = r.choice("+-*/%")
        if op in "/%":
            self.must(lines, runs, pad, "%s != %s(0)" % (b, t),
                      lambda e: e[b] != 0)
            if t[0] == "i" and op == "/":
                if r.random() < .5:
                    self.must(lines, runs, pad, "%s != %s(-1)" % (b, t),
                              lambda e: e[b] != -1)
                else:
                    self.must(lines, runs, pad, "%s != %s(%d)" % (a, t, low),
                              lambda e: e[a] != low)
        elif t[0] != "i":
            if op == "+":
                self.must(lines, runs, pad, "%s <= %s(%d) - %s" % (a, t, high,
                                                                   b),
                          lambda e: e[a] + e[b] <= high)
            elif op == "-":
                self.must(lines, runs, pad, "%s <= %s" % (b, a),
                          lambda e: e[b] <= e[a])
            else:
                self.must(lines, runs, pad, "%s != %s(0)" % (b, t),
                          lambda e: e[b] != 0)
                self.must(lines, runs, pad, "%s <= %s(%d) / %s" % (a, t, high,
                                                                   b),
                          lambda e: e[a] * e[b] <= high)
        else:
            m = high // 2 if op != "*" else int((high + 1) ** .5) - 1
            for x in dict.fromkeys((a, b)):
                self.must(lines, runs, pad,
                          "%s >= %s(%d) && %s <= %s(%d)" % (x, t, -m, x, t, m),
                          lambda e, x=x: -m <= e[x] <= m)

        def divide(e):
            q = abs(e[a]) // abs(e[b])
            q = q if (e[a] < 0) == (e[b] < 0) else -q
            return q if op == "/" else e[a] - q * e[b]
        return self.let(lines, runs, pad, scope, t, "%s %s %s" % (a, op, b),
                        {"+": lambda e: e[a] + e[b], "-": lambda e: e[a] - e[b],
                         "*": lambda e: e[a] * e[b]}.get(op, divide))

    def block(self, outer, result, depth, size, pad):
        r, scope = self.r, list(outer)
        lines, runs = [], []
        for _ in range(size):
            k = r.random()
            if depth and k < .25:
                c, test = self.condition(scope)
                back = r.random() < .6
                a, x = self.block(scope, result, depth - 1, r.randint(0, 2),
                                  pad + "    ")
                if back:
                    lines.append("%sif (%s) {\n%s%s} else { };" % (
                        pad, c, self.returning(a, pad), pad))

                    def step(e, test=test, x=x):
                        if test(e):
                            raise Back(x(dict(e)))
                    runs.append(step)
                    continue
                n = self.fresh()
                b, y = self.block(scope, result, depth - 1, r.randint(0, 2),
                                  pad + "    ")
                lines.append("%slet %s = if (%s) {\n%s%s} else {\n%s%s};" % (
                    pad, n, c, a, pad, b, pad))

                def step(e, n=n, test=test, x=x, y=y):
                    e[n] = (x if test(e) else y)(dict(e))
                runs.append(step)
                scope.append((n, result))
            elif k < .42:
                c, test = self.claim(scope)
                self.must(lines, runs, pad, c, test)
            elif k < .5:
                n = self.fresh()
                c, test = self.condition(scope)
                self.let(lines, runs, pad, scope, "bool", c, test)
            else:
                self.compute(lines, runs, pad, scope,
                             r.choice(self.main_types))
        end, last = self.name(scope, result)
        lines.append(pad + end)

        def run(e):
            for step in runs:
                step(e)
            return last(e)
        return "\n".join(lines) + "\n", run

    def returning(self, text, pad):
        head, _, tail = text.rstrip("\n").rpartition("\n")
        return (head + "\n" if head else "") + "%s    return %s;\n" % (
            pad, tail.strip())

    def claim(self, scope):
        """Something that may or may not hold, without a call."""
        known = [(n, t) for n, t in scope if t != "bool" and t[0] != "m"]
        if not known:
            return self.literal("bool", True)
        n, t = self.r.choice(known)
        other, y = self.name(scope, t)
        op = self.r.choice(["<", "<=", ">=", "!=", ">"])
        if self.r.random() < .4:
            other, y = self.literal(t, self.r.choice(bounds(t)))
        z = {"<": lambda p, q: p < q, "<=": lambda p, q: p <= q,
             ">=": lambda p, q: p >= q, "!=": lambda p, q: p != q,
             ">": lambda p, q: p > q}[op]
        return "%s %s %s" % (n, op, other), lambda e: z(e[n], y(e))


def driver(program, inputs):
    _, types, result, _ = program.functions[-1]
    rows = []
    for given in inputs:
        args = ["(%s)%s" % (C[t], str(v).lower() if t == "bool" else
                            "%dULL" % (v % (1 << 64)))
                for v, t in zip(given, types)]
        rows.append('ONE(f(%s))' % ", ".join(args))
    signed = result[0] == "i"
    return """#include "p.h"
#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>
#define ONE(call) do { fflush(stdout); pid_t p = fork(); int s; \\
  if (!p) { fclose(stderr); printf("%s\\n", (%s)call); fflush(stdout); \\
  _exit(0); } \\
  waitpid(p, &s, 0); if (!WIFEXITED(s)) printf("died\\n"); \\
  else if (WEXITSTATUS(s)) printf("trap %%d\\n", WEXITSTATUS(s)); } while (0)
int main(void) {
%s
}
""" % ("%lld" if signed else "%llu", "long long" if signed else
       "unsigned long long", "\n".join("    %s;" % x for x in rows))


def spans(text):
    """The place of each assert, in the order of the text."""
    return [m.start() for m in re.finditer(rb"assert\(", text)]


def compiled(compiler, where, program, inputs):
    """What the C does, with a trap told by the place of its assert."""
    subprocess.run([compiler, "--emit-c-library", where + "/p",
                    where + "/p.nl", "--c-map"], check=True)
    with open(where + "/p.c", "rb") as f:
        c = f.read()
    with open(where + "/p_map.jsonl") as f:
        ranges = [x for x in map(json.loads, f) if "c" in x]
    with open(where + "/p.nl", "rb") as f:
        places = spans(f.read())
    marks, out, last = [], [], 0
    for m in re.finditer(rb"abort\(\);", c):
        at = m.start()
        inner = min((x for x in ranges if x["c"][0] <= at < x["c"][1]),
                    key=lambda x: x["c"][1] - x["c"][0])
        if inner["source"][0] not in places:
            raise SystemExit("no assert at %r" % inner)
        marks.append(inner["source"][0])
        out += [c[last:m.start()], b"_Exit(%d);" % len(marks)]
        last = m.end()
    if len(marks) > 250:
        raise SystemExit("too many asserts")
    with open(where + "/p.c", "wb") as f:
        f.write(b"".join(out) + c[last:])
    with open(where + "/d.c", "w") as f:
        f.write(driver(program, inputs))
    subprocess.run(["gcc-14", "-std=gnu17", "-O1", "-w", "-o", where + "/d",
                    where + "/d.c", where + "/p.c"], check=True)
    got = subprocess.run([where + "/d"], capture_output=True, text=True,
                         check=True).stdout.split("\n")[:-1]
    return [("trap", marks[int(x.split()[1]) - 1]) if x.startswith("trap") else
            ("value", int(x)) for x in got]


def by_llvm(where, unit, program, inputs):
    """What the IR does when LLVM compiles it. The small functions of C only
    bring the arguments into the form of LLVM."""
    _, types, result, _ = program.functions[-1]
    text, marks = llvm.write(unit)
    bits = lambda t: 1 if t == "bool" else unit.types[t].bits
    cut = ["  %%b%d = trunc i64 %%w%d to i%d" % (i, i, bits(t)) if bits(t) < 64
           else "  %%b%d = add i64 %%w%d, 0" % (i, i)
           for i, t in enumerate(types)]
    back = ("  ret i64 %r" if bits(result) == 64 else "  %%s = %s i%d %%r to "
            "i64\n  ret i64 %%s" % ("sext" if result[0] == "i" else "zext",
                                   bits(result)))
    text += "define i64 @entry(%s) {\n%s\n  %%r = call i%d @pank_f(%s)\n%s\n}\n" % (
        ", ".join("i64 %%w%d" % i for i in range(len(types))), "\n".join(cut),
        bits(result), ", ".join("i%d %%b%d" % (bits(t), i)
                                for i, t in enumerate(types)), back)
    with open(where + "/q.ll", "w") as f:
        f.write(text)
    with open(where + "/p.h", "w") as f:
        f.write("#include <stdint.h>\n#include <stdbool.h>\n#include "
                "<stddef.h>\nunsigned long long entry(%s);\n#define f entry\n"
                % ", ".join(["unsigned long long"] * len(types)))
    with open(where + "/e.c", "w") as f:
        f.write(driver(program, inputs))
    subprocess.run(["clang", "-O1", "-w", "-o", where + "/e", where + "/e.c",
                    where + "/q.ll"], check=True)
    got = subprocess.run([where + "/e"], capture_output=True, text=True,
                         check=True).stdout.split("\n")[:-1]
    return [("trap", marks[int(x.split()[1]) - 1]) if x.startswith("trap") else
            ("value", int(x)) for x in got]


def one(job):
    compiler, seed = job
    program = Program(seed)
    r = random.Random(seed + 1)
    stats = {"programs": 1}

    def add(k, n=1):
        stats[k] = stats.get(k, 0) + n

    with tempfile.TemporaryDirectory() as where:
        with open(where + "/p.nl", "w") as f:
            f.write(program.text)
        unit = ir.Unit(compiler, where + "/p.nl")
        if not unit.accepted:
            m = re.search(r"\[([A-Z0-9-]+)\]", unit.refusal)
            return {"refused by CHECK": 1,
                    "refused " + (m.group(1) if m else "?"): 1}, None
        places = spans(unit.text)
        name, types, result, call = program.functions[-1]
        params = [p["name"] for p in unit.functions[name]["parameters"]]
        answers = {}
        for e in (Bits, Whole):
            whole = prove.Whole_unit(unit, {}, 1500, (e,))
            answers[e.name] = whole.decided(name)
        prove.better(answers["bits"], answers["integers"])
        inputs = [[r.random() < .5 if t == "bool" else program.pick(t)
                   for t in types] for _ in range(40)]
        # Values near those of the text reach more of the paths.
        words = [int(x) for x in re.findall(r"\((-?\d+)\)", program.text)]
        for _ in range(40 if words else 0):
            inputs.append([r.random() < .5 if t == "bool" else
                           min(max(r.choice(words) + r.randint(-1, 1),
                                   bounds(t)[0]), bounds(t)[1])
                           for t in types])
        refuted = []
        for e, all_of in answers.items():
            for a in all_of:
                add(e + " " + a["answer"])
                if a["answer"] == "refuted":
                    refuted.append((len(inputs), a))
                    inputs.append([a["input"][p] for p in params])
        ran = compiled(compiler, where, program, inputs)
        wrong = []
        for given, c, d in zip(inputs, ran, by_llvm(where, unit, program,
                                                    inputs)):
            if c != d:
                wrong.append("C %r, LLVM %r for %r" % (c, d, given))
            add("runs")
            try:
                v = call(given)
                mine = ("value", int(v) % (1 << 64) if result[0] != "i"
                        else v)
            except Trap:
                mine = ("trap",)
            if c[:len(mine)] != mine:
                wrong.append("C %r, the specification %r for %r" % (c, mine,
                                                                    given))
            try:
                v = ("value", int(ir.run(unit, name, given, {})))
            except ir.Stop as s:
                v = ("trap" if s.why == "assert" else s.why, s.at[0])
            if v != c:
                wrong.append("C %r, the IR %r for %r" % (c, v, given))
            add("trapped" if c[0] == "trap" else "returned")
        for i, a in refuted:
            if ran[i] != ("trap", a["byte"][0]):
                wrong.append("Z3 refutes %r, C %r" % (a, ran[i]))
        fails = {c[1] for c in ran if c[0] == "trap"}
        for e, all_of in answers.items():
            # Each way to an assert has to be proved before it is safe.
            at = {}
            for a in all_of:
                if a["kind"] == "assert":
                    at.setdefault(a["byte"][0], []).append(a["answer"])
                elif a["answer"] == "refuted":
                    wrong.append("%s: CHECK accepts what Z3 refutes: %r" % (e,
                                                                          a))
            for b, got in at.items():
                if set(got) == {"proved"} and b in fails:
                    wrong.append("%s: proved, but C traps at %d" % (e, b))
        # The value of a run, asked as a contract with the input fixed.
        picked = [i for i in range(len(inputs)) if ran[i][0] == "value"]
        for i in r.sample(picked, min(2, len(picked))):
            say = lambda n, v: (n if v else "!" + n) if isinstance(
                v, bool) else "%s == %d" % (n, v)
            need = [say(p, v) for p, v in zip(params, inputs[i])]
            v = bool(ran[i][1]) if result == "bool" else ran[i][1]
            if result == "bool":
                good, bad = say("result", v), say("result", not v)
            else:
                good, bad = "result == %d" % v, "result != %d" % v
            for e in (Bits, Whole):
                for text, want in ((good, "proved"), (bad, "refuted")):
                    rules = {name: {
                        "requires": [(x, contracts.parse(x)) for x in need],
                        "ensures": [(text, contracts.parse(text))],
                        "contract": False}}
                    got = prove.Whole_unit(unit, rules, 1500, (e,)).decided(
                        name)
                    reached = [a["answer"] for a in got
                               if a["kind"] == "ensures"]
                    add("values asked")
                    if want == "proved" and set(reached) - {want}:
                        # Not reached ways are proved as well.
                        add("value " + "/".join(sorted(set(reached))))
                        if "refuted" in reached:
                            wrong.append("%s: %s refuted for %r" % (e.name,
                                                                   text, need))
                    elif want == "refuted" and want not in reached:
                        add("value not refuted " + "/".join(sorted(set(
                            reached))))
                        if "undecided" not in reached:
                            wrong.append("%s: %s not refuted for %r" % (
                                e.name, text, need))
    return stats, wrong and (seed, wrong, program.text)


def safe(job):
    try:
        return one(job)
    except (Exception, SystemExit) as e:
        return {"programs": 1, "stopped": 1}, (job[1], [repr(e)], "")


def main():
    compiler, first, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else os.cpu_count()
    total, failed = {}, []
    with ProcessPoolExecutor(jobs) as pool:
        for stats, bad in pool.map(safe, [(compiler, s) for s in
                                          range(first, first + count)],
                                   chunksize=4):
            for k, n in stats.items():
                total[k] = total.get(k, 0) + n
            if bad:
                failed.append(bad)
    for k in sorted(total):
        print("%8d %s" % (total[k], k))
    print("%8d programs with a difference" % len(failed))
    for seed, wrong, text in failed[:5]:
        print("seed %d" % seed, *wrong[:4], text, sep="\n  ")
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())

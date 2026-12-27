"""Random callers and callees that share relations of numbers (#2590).

calls.py NEWLANGC COUNT SEED [JOBS]: programs whose functions return the end of
a loop, an Option or a struct of numbers, and callers that use the result with
facts of their own. An interpreter runs each accepted program on many inputs,
with the exact numbers of usize. A step out of range in one is a wrong accept.
"""
import random
import subprocess
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

TOP, LONG = 2**64 - 1, 2**63 - 1


class Wrong(Exception):
    pass


class Stop(Exception):
    pass


class Leave(Exception):
    def __init__(self, kind, value):
        self.kind, self.value = kind, value


# Expressions are (text, function of the environment).
def num(n):
    return f"usize({n})", lambda e: n


def var(name):
    return name, lambda e: e[name]


def length(s):
    return f"len({s})", lambda e: e[s][1]


def fit(n):
    if not 0 <= n <= TOP:
        raise Wrong(n)
    return n


def op(sign, a, b):
    def run(e):
        x, y = a[1](e), b[1](e)
        if sign in "/%":
            if not y:
                raise Wrong("0")
            return x // y if sign == "/" else x % y
        return fit(x + y if sign == "+" else x - y if sign == "-" else x * y)

    def text(t):
        return "{ %s }" % t if " " in t and not t.startswith("{") else t
    return f"{text(a[0])} {sign} {text(b[0])}", run


def compare(sign, a, b):
    rel = {"<": int.__lt__, "<=": int.__le__, "==": int.__eq__,
           "!=": int.__ne__, ">": int.__gt__, ">=": int.__ge__}[sign]
    return f"{a[0]} {sign} {b[0]}", lambda e: rel(a[1](e), b[1](e))


def element(s, i):
    def run(e):
        base, n = e[s]
        at = i[1](e)
        if at >= n:
            raise Wrong("element")
        return (base + at) * 2654435761 % 4294967291 % 3
    return f"read(element({s}, {i[0]}))", run


class Make:
    def __init__(self, r):
        self.r = r
        self.kind = r.choice(["usize", "Option", "Pair"])
        self.fresh = 0

    def atom(self, names):
        k = self.r.random()
        if k < 0.17:
            return num(self.r.choice([0, 0, 1, 1, 2, 3]))
        return length("s") if k < 0.35 else var(self.r.choice(names))

    def expression(self, names, depth=1):
        r = self.r
        if depth == 0 or r.random() < 0.45:
            return self.atom(names)
        sign = r.choice("+++---/%*")
        right = self.expression(names, 0)
        if sign in "/%*" and r.random() < 0.8:
            right = num(r.choice([1, 2, 3]))
        return op(sign, self.expression(names, depth - 1), right)

    def test(self, names):
        return compare(self.r.choice(["<", "<", "<=", "<=", "==", "!=", ">", ">="]),
                       self.expression(names, self.r.random() < 0.2),
                       self.atom(names))

    def scan(self, names, index, sign=None):
        """index < len(s) && read(element(s, index)) == k"""
        r = self.r
        bound = compare(r.choice(["<"] * 9 + ["<="]), var(index), length("s"))
        read = element("s", var(index))
        k = r.choice([0, 1])
        eq = r.choice(["==", "!="])
        return (f"{bound[0]} && {read[0]} {eq} u8({k})",
                lambda e: bound[1](e) and (read[1](e) == k) == (eq == "=="))

    def result(self, names):
        a, b = self.expression(names), self.expression(names)
        if self.kind == "usize":
            return a
        if self.kind == "Option":
            if self.r.random() < 0.3:
                return "Option<usize>::None", lambda e: None
            return f"Option<usize>::Some({a[0]})", lambda e: a[1](e)
        return (f"Pair {{ x: {a[0]}, y: {b[0]} }}",
                lambda e: (a[1](e), b[1](e)))

    def let(self, names):
        name = f"v{self.fresh}"
        self.fresh += 1
        a = self.expression(names)
        return name, a

    def loop(self, names, finish, inside=None):
        """The text and the run of a loop. finish(names) gives its exits."""
        r = self.r
        n = self.fresh
        self.fresh += 1
        i, m = f"i{n}", f"m{n}"
        two = r.random() < 0.5
        start, other = self.atom(names), self.atom(names)
        mine = names + [i] + ([m] if two else [])
        test = self.scan(mine, i) if r.random() < 0.5 else self.test(mine)
        lines, steps, seen = [], [], mine
        if inside:
            text, step, seen = inside(mine)
            lines.append(text)
            steps.append(step)
        grow = r.random() < 0.8
        first = op("+", var(i), num(r.choice([1, 1, 1, 2]))) if grow else \
            self.expression(seen)
        if inside and r.random() < 0.7:
            first = self.expression([x for x in seen if x not in names], 1)
        second = r.choice([op("+", var(m), num(1)), var(m),
                           self.expression(seen)]) if two else None
        leave = finish(mine)
        early = finish(seen) if r.random() < 0.3 else None
        gate = self.test(seen)
        params = f"{i} = {start[0]}" + (f", {m} = {other[0]}" if two else "")
        args = first[0] + (f", {second[0]}" if two else "")
        body = " ".join(lines)
        go = f"continue({args});"
        if early:
            go = f"if ({gate[0]}) {{ {early[0]} }} else {{ {go} }}"
        text = (f"loop ({params}) {{ if ({test[0]}) {{ {body} {go} }} "
                f"else {{ {leave[0]} }} }}")

        def run(e):
            e[i] = start[1](e)
            if two:
                e[m] = other[1](e)
            while True:
                e["fuel"] -= 1
                if e["fuel"] < 0:
                    raise Stop
                if not test[1](e):
                    return leave[1](e)
                for step in steps:
                    step(e)
                if early and gate[1](e):
                    return early[1](e)
                a = first[1](e)
                if two:
                    e[m] = second[1](e)
                e[i] = a
        return text, run

    def leave(self, kind):
        def finish(names):
            a = self.result(names)

            def run(e):
                raise Leave(kind, a[1](e))
            return f"{kind} {a[0]};", run
        return finish

    def callee(self):
        names = ["a", "b"]
        r = self.r
        head, pre = "", None
        if r.random() < 0.4:
            t, v = self.test(names), self.result(names)
            head = f"if ({t[0]}) {{ return {v[0]}; }} else {{ }}; "
            pre = t, v
        body = self.loop(names, self.leave(r.choice(["break", "return"]))) \
            if r.random() < 0.8 else None
        tail = None if body else self.result(names)

        def run(e):
            if pre and pre[0][1](e):
                return pre[1][1](e)
            if not body:
                return tail[1](e)
            try:
                body[1](e)
            except Leave as out:
                return out.value
        return head + (body[0] if body else tail[0]), run

    def call(self, names, callee):
        """let c = g(s, x, y), and the names of the numbers in it"""
        x, y = self.atom(names), self.atom(names)
        n = self.fresh
        self.fresh += 1
        c = f"c{n}"

        def run(e):
            inner = {"s": e["s"], "a": x[1](e), "b": y[1](e), "fuel": e["fuel"]}
            e[c] = callee[1](inner)
            e["fuel"] = inner["fuel"]
        text = f"let {c} = g(s, {x[0]}, {y[0]});"
        if self.kind == "usize":
            return text, run, [c]
        if self.kind == "Pair":
            def both(e):
                run(e)
                e[c + "@x"], e[c + "@y"] = e[c]
            return text, both, [c + "@x", c + "@y"]
        other = self.atom(names)

        def chosen(e):
            run(e)
            e[f"p{n}"] = other[1](e) if e[c] is None else e[c]
        return (f"{text} let p{n} = match {c} {{ Option::None => "
                f"{{ {other[0]} }}, Option::Some(found) => {{ found }} }};",
                chosen, [f"p{n}"])

    def use(self, names, fresh):
        r = self.r
        k = r.random()
        got = var(r.choice(fresh))
        if k < 0.35:
            start, size = got, None
            if r.random() < 0.6:
                size = op("-", self.atom(names + fresh), got)
            else:
                start, size = self.atom(names + fresh), got

            def run(e):
                a, n = start[1](e), size[1](e)
                if a + n > e["s"][1]:
                    raise Wrong("subspan")
                return n
            return f"len(subspan(s, {start[0]}, {size[0]}))", run
        if k < 0.6:
            t = got if r.random() < 0.7 else self.expression(fresh)
            a = element("s", t)
            return (f"if ({a[0]} == u8(0)) {{ usize(1) }} else {{ usize(0) }}",
                    lambda e: int(a[1](e) == 0))
        return op(r.choice("+--"), *r.sample(
            [got, self.atom(names + fresh)], 2))

    def caller(self, callee):
        r = self.r
        names = ["a", "b"]
        gate = self.test(names) if r.random() < 0.5 else None
        text, call, fresh = self.call(names, callee)
        around = r.random() < 0.5

        def body(names):
            text, call, fresh = self.call(names, callee)
            check = self.test(names + fresh) if r.random() < 0.6 else None
            used = self.use(names, fresh)
            n = f"u{self.fresh}"
            self.fresh += 1
            value = f"{{ {used[0]} }}" if used[0].startswith("if") else used[0]
            if check:
                value = f"if ({check[0]}) {{ {used[0]} }} else {{ usize(0) }}"

            def run(e):
                call(e)
                e[n] = used[1](e) if not check or check[1](e) else 0
            return f"{text} let {n} = {value};", run, names + fresh + [n]
        if around:
            self_kind, self.kind_saved = self.kind, self.kind

            def finish(names):
                a = self.expression(names, 0)

                def run(e):
                    raise Leave("break", a[1](e))
                return f"break {a[0]};", run
            text, run = self.loop(names, finish, body)
        else:
            t, step, seen = body(names)
            last = self.expression(seen, 0)
            text = f"{t} {last[0]}"

            def run(e):
                step(e)
                raise Leave("break", last[1](e))
        if gate:
            text = f"if ({gate[0]}) {{ {text} }} else {{ usize(0) }}"

        def whole(e):
            if gate and not gate[1](e):
                return 0
            try:
                run(e)
            except Leave as out:
                return out.value
        return text, whole


def program(seed):
    m = Make(random.Random(seed))
    callee = m.callee()
    caller = m.caller(callee)
    kind = {"usize": "usize", "Option": "Option<usize>", "Pair": "Pair"}[m.kind]
    text = ("struct Pair { x: usize, y: usize }\n"
            f"fn g(s: span<read,u8>, a: usize, b: usize) -> {kind} "
            f"{{ {callee[0]} }}\n"
            "fn f(s: span<read,u8>, a: usize, b: usize) -> usize "
            f"{{ {caller[0]} }}\n"
            "fn main() -> i32 { i32(0) }\n")
    return text, callee, caller


def wrong(seed, callee, caller):
    r = random.Random(seed + 1)
    lengths = [0, 1, 2, 3, 5, 8, LONG, LONG - 1]
    for trial in range(400):
        n = r.choice(lengths[:6] if trial % 4 else lengths)
        near = [0, 1, 2, 3, max(n - 1, 0), n, n + 1, TOP, TOP - 1, LONG]
        s = r.randrange(1000), n
        e = {"s": s, "a": r.choice(near), "b": r.choice(near), "fuel": 400}
        given = dict(e)
        for run in (callee, caller):
            try:
                run[1](dict(e))
            except Stop:
                pass
            except Wrong as why:
                return f"{given} {why}"
    return None


def one(seed):
    text, callee, caller = program(seed)
    with tempfile.NamedTemporaryFile("w", suffix=".nl") as f:
        f.write(text)
        f.flush()
        begin = time.time()
        try:
            out = subprocess.run([COMPILER, "--check", f.name], timeout=60,
                                 capture_output=True, text=True)
        except subprocess.TimeoutExpired:
            return seed, "slow", 60, text
    took = time.time() - begin
    if out.returncode not in (0, 3):
        return seed, "other", took, text + out.stderr[:300]
    if out.returncode:
        return seed, "refused", took, out.stderr.split("[")[-1].split("]")[0]
    bad = wrong(seed, callee, caller)
    return seed, "WRONG" if bad else "accepted", took, f"{text}{bad}"


COMPILER = sys.argv[1]
if __name__ == "__main__":
    count, seed = int(sys.argv[2]), int(sys.argv[3])
    tally, slow = {}, []
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 4) as pool:
        for n, verdict, took, text in pool.imap_unordered(
                one, range(seed, seed + count), 8):
            tally[verdict] = tally.get(verdict, 0) + 1
            slow.append((took, n))
            if verdict in ("WRONG", "slow", "other") and tally[verdict] <= 5:
                print(n, verdict, text, flush=True)
    print(tally, "slowest", sorted(slow)[-3:])
    sys.exit(bool(tally.get("WRONG") or tally.get("other")))

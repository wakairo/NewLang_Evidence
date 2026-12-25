#!/usr/bin/env python3
"""Random programs with several heap arrays, judged without the compiler.

  heapfuzz.py NEWLANGC FIRST COUNT [--native] [--save DIR]

Each program allocates, reads, writes, moves, packs, chooses and releases
arrays, and most programs carry one or two mistakes. The evaluator below runs
every program for all small inputs and all allocation failures, and calls it
unsafe when one run reads outside, releases twice, uses a released or moved
array, or loses one. An accepted unsafe program is a false acceptance. With
--native, accepted programs run under ASan, and the values have to agree.
"""
import collections
import itertools
import os
import random
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

H = "HeapArray<u8>"
HEAD = f"""struct Text {{ data: {H}, used: usize }}
struct Two {{ p: {H}, q: {H} }}
fn mix(o: ref<write,u32>, x: u8) -> unit {{
    let old = read(o);
    let low = old % u32(10007);
    let up = low * u32(31);
    store(o, up + u32(x))
}}
fn same(a: {H}) -> {H} {{ a }}
fn drop(a: {H}) -> unit {{ release_heap(a) }}
fn pick(c: bool, a: {H}, b: {H}) -> {H} {{
    if (c) {{ release_heap(b); a }} else {{ release_heap(a); b }}
}}
fn first(c: bool, a: {H}, b: {H}) -> {H} {{
    if (c) {{ release_heap(b); return a; }} else {{ unit }};
    release_heap(a);
    b
}}
fn cross(c: bool, a: {H}, b: {H}) -> Two {{
    if (c) {{ Two {{ p: a, q: b }} }} else {{ Two {{ p: b, q: a }} }}
}}
fn make(n: usize) -> Option<{H}> {{ try_heap_array<u8>(n) }}
fn maybe(c: bool, n: usize) -> Option<{H}> {{
    if (c) {{ try_heap_array<u8>(n) }} else {{ Option<{H}>::None }}
}}
fn put(t: ref<write,Text>, x: u8) -> unit {{
    let s = array_span(t@data);
    let u = read(t@used);
    if (u < len(s)) {{ store(element(s, u), x); store(t@used, u + usize(1)) }} else {{ unit }}
}}
"""


class Bad(Exception):
    pass


class Leave(Exception):
    pass


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.k = 0
        self.mistakes = self.r.choice((0, 1, 1, 2))

    def slip(self, p):
        if self.mistakes and self.r.random() < p:
            self.mistakes -= 1
            return True
        return False

    def name(self, p):
        self.k += 1
        return f"{p}{self.k}"

    def number(self):
        return self.r.choice(["n", "n", "m", "m", "usize(2)", "usize(3)", "usize(0)"])

    def cleanup(self, live):
        """Every way out releases what it holds."""
        out = [("drop", v, k) for v, k in live.items()]
        self.r.shuffle(out)
        if out and self.slip(.12):
            out.pop()
        if out and self.slip(.04):
            out.append(out[0])
        return out

    def use(self, v, kind):
        i = self.r.choice(["i", "i", "usize(0)", "usize(1)"])
        good = ("len", None)
        guard = good if not self.slip(.35) else self.r.choice(
            [("n", None), ("m", None), ("usize(2)", None), ("le", None), ("none", None)])
        if guard == good and self.r.random() < .3 and self.known.get(v):
            guard = (self.known[v], None)
        after = None
        if self.slip(.08):
            after = self.r.choice(["release", "move"])
        return ("use", v, kind, self.r.choice("rw"), i, guard[0], self.r.randrange(1, 9), after,
                self.r.random() < .4)

    def block(self, live, depth, count):
        out = []
        for _ in range(count):
            arrays = [v for v, k in live.items() if k == "h"]
            texts = [v for v, k in live.items() if k == "t"]
            op = self.r.random()
            if (not live or op < .22) and len(live) < 4:
                v = self.name("a")
                size = self.number()
                how = self.r.choice(["try", "try", "make", "maybe"])
                out.append(("new", v, size, how, self.cleanup(live)))
                live[v] = "h"
                if how == "try":
                    self.known[v] = size
            elif not live:
                continue
            elif op < .5:
                v = self.r.choice(list(live))
                out.append(self.use(v, live[v]))
            elif op < .58 and arrays:
                v, w = self.r.choice(arrays), self.name("b")
                how = self.r.choice(["let", "same"])
                out.append(("move", w, v, how))
                if how == "let":
                    self.known[w] = self.known.get(v)
                if not self.slip(.1):
                    del live[v]
                live[w] = "h"
            elif op < .66 and arrays:
                v, w = self.r.choice(arrays), self.name("t")
                out.append(("pack", w, v))
                del live[v]
                live[w] = "t"
            elif op < .72 and texts:
                v, w = self.r.choice(texts), self.name("d")
                out.append(("open", w, v))
                del live[v]
                live[w] = "h"
            elif op < .80 and len(arrays) > 1:
                a, b = self.r.sample(arrays, 2)
                how = self.r.choice(["pick", "first", "cross", "if"])
                w, x = self.name("e"), self.name("e")
                out.append(("two", how, w, x, a, b))
                del live[a], live[b]
                live[w] = "h"
                if how == "cross":
                    live[x] = "h"
                if self.slip(.3):
                    self.known[w] = self.known.get(a)
            elif op < .86:
                v = self.r.choice(list(live))
                out.append(("drop", v, live[v]))
                if not self.slip(.12):
                    del live[v]
            elif op < .95 and depth < 2:
                gone = [v for v in live if self.r.random() < .25]
                keep = {v: k for v, k in live.items() if v not in gone}
                arms = []
                for _ in range(2):
                    inner = dict(live)
                    arm = self.block(inner, depth + 1, self.r.randrange(0, 3))
                    if self.r.random() < .2:
                        arm += self.cleanup(inner) + [("return",)]
                    else:
                        extra = [v for v in inner if v not in keep]
                        lost = [v for v in keep if v not in inner]
                        for v in lost:
                            keep.pop(v)
                        arm += self.cleanup({v: inner[v] for v in extra})
                        arm.append(("keeps", inner))
                    arms.append(arm)
                # An owner that one arm gave away is gone in the other too.
                for arm in arms:
                    if arm and arm[-1][0] == "keeps":
                        inner = arm.pop()[1]
                        done = {s[1] for s in arm if s[0] == "drop"}
                        for v in live:
                            if v not in keep and v in inner and v not in done and not self.slip(.1):
                                arm.append(("drop", v, live[v]))
                out.append(("if", self.r.choice(["c", "i < n", "n < m"]), *arms))
                live = self.replace(live, keep)
            elif depth == 0 and op < .98 and arrays:
                v = self.r.choice(arrays)
                out.append(("loop", v, self.r.randrange(1, 9), self.slip(.1)))
        return out

    @staticmethod
    def replace(live, keep):
        for v in list(live):
            if v not in keep:
                del live[v]
        return live

    def program(self):
        self.known = {}
        live = {}
        body = self.block(live, 0, self.r.randrange(4, 12))
        return body + self.cleanup(live)


def emit(body, pad=1):
    s = "    " * pad
    for st in body:
        op = st[0]
        if op == "new":
            _, v, size, how, undo = st
            call = {"try": f"try_heap_array<u8>({size})", "make": f"make({size})", "maybe": f"maybe(c, {size})"}[how]
            yield f"{s}let {v} = match {call} {{"
            yield f"{s}    None => {{"
            yield from emit(undo, pad + 2)
            yield f"{s}        return unit;"
            yield f"{s}    }},"
            yield f"{s}    Some(k) => {{ k }},"
            yield f"{s}}};"
        elif op == "use":
            _, v, kind, mode, i, guard, x, after, field = st
            limit = {"len": "len(s)", "le": "len(s)", "none": ""}.get(guard, guard)
            word = "write" if mode == "w" else "read"
            place, span = (f"{v}@data", "array_span(r)") if kind == "t" and field else (
                (v, "array_span(r@data)") if kind == "t" else (v, "array_span(r)"))
            act = f"store(element(s, {i}), u8({x})); mix(o, u8({x}))" if mode == "w" else f"mix(o, read(element(s, {i})))"
            early = {None: "", "release": f"release_heap({v}); " if kind == "h" else f"end({v}); ",
                     "move": f"let z{x} = {v}; "}[after]
            test = act if guard == "none" else f"if ({i} {'<=' if guard == 'le' else '<'} {limit}) {{ {act} }} else {{ unit }}"
            yield f"{s}loan_{word}({place}) {{ |r| let s = {span}; {early}{test} }};"
        elif op == "move":
            yield f"{s}let {st[1]} = {st[2] if st[3] == 'let' else f'same({st[2]})'};"
        elif op == "pack":
            yield f"{s}let {st[1]} = Text {{ data: {st[2]}, used: usize(0) }};"
            yield f"{s}loan_write({st[1]}) {{ |r| put(r, u8(7)) }};"
        elif op == "open":
            yield f"{s}let Text {{ data: {st[1]}, used: u{st[1]} }} = {st[2]};"
        elif op == "two":
            _, how, w, x, a, b = st
            if how == "cross":
                yield f"{s}let Two {{ p: {w}, q: {x} }} = cross(c, {a}, {b});"
            elif how == "if":
                yield f"{s}let {w} = if (c) {{ release_heap({b}); {a} }} else {{ release_heap({a}); {b} }};"
            else:
                yield f"{s}let {w} = {how}(c, {a}, {b});"
        elif op == "drop":
            yield f"{s}{'release_heap' if st[2] == 'h' else 'end'}({st[1]});"
        elif op == "return":
            yield f"{s}return unit;"
        elif op == "loop":
            _, v, x, wrong = st
            yield f"{s}loan_write({v}) {{ |r| let s = array_span(r); loop (j = usize(0)) {{"
            yield f"{s}    if (j {'<=' if wrong else '<'} len(s)) {{ store(element(s, j), u8({x})); continue(j + usize(1)); }} else {{ break unit; }} }} }};"
        elif op == "if":
            yield f"{s}if ({st[1]}) {{"
            yield from emit(st[2], pad + 1)
            yield f"{s}    unit"
            yield f"{s}}} else {{"
            yield from emit(st[3], pad + 1)
            yield f"{s}    unit"
            yield f"{s}}};"


class Run:
    def __init__(self, n, m, i, c, fail):
        self.v = dict(n=n, m=m, i=i, c=c)
        self.fail, self.count, self.acc, self.env, self.heap = fail, 0, 0, {}, []

    def num(self, e):
        return self.v[e] if e in self.v else int(e[6:-1])

    def mix(self, x):
        self.acc = self.acc % 10007 * 31 + x

    def take(self, v):
        a = self.env.get(v)
        if a is None:
            raise Bad("moved")
        self.env[v] = None
        return a

    def release(self, a):
        if self.heap[a] is None:
            raise Bad("twice")
        self.heap[a] = None

    def data(self, a):
        if self.heap[a] is None:
            raise Bad("released")
        return self.heap[a]

    def body(self, b):
        for st in b:
            op = st[0]
            if op == "new":
                _, v, size, how, undo = st
                if how == "maybe" and not self.v["c"]:
                    got = None
                else:
                    self.count += 1
                    got = None if self.fail >> (self.count - 1) & 1 and self.num(size) else self.num(size)
                if got is None:
                    self.body(undo)
                    raise Leave
                self.heap.append([0] * got)
                self.env[v] = len(self.heap) - 1
            elif op == "use":
                _, v, kind, mode, i, guard, x, after, _ = st
                a = self.env.get(v)
                if a is None:
                    raise Bad("moved")
                d = self.data(a)
                k = self.num(i)
                if after == "release":
                    self.release(self.take(v))
                elif after == "move":
                    self.take(v)
                ok = {"len": k < len(d), "le": k <= len(d), "none": True}.get(guard)
                if ok is None:
                    ok = k < self.num(guard)
                if ok:
                    if k >= len(d):
                        raise Bad("outside")
                    if after:
                        raise Bad("lent")
                    if mode == "w":
                        d[k] = x
                    self.mix(d[k])
            elif op == "move":
                a = self.take(st[2])
                self.env[st[1]] = a
            elif op == "pack":
                a = self.take(st[2])
                d = self.data(a)
                if d:
                    d[0] = 7
                self.env[st[1]] = a
            elif op == "open":
                self.env[st[1]] = self.take(st[2])
            elif op == "two":
                _, how, w, x, a, b = st
                p, q = self.take(a), self.take(b)
                if not self.v["c"]:
                    p, q = q, p
                self.env[w] = p
                if how == "cross":
                    self.env[x] = q
                else:
                    self.release(q)
            elif op == "drop":
                self.release(self.take(st[1]))
            elif op == "return":
                raise Leave
            elif op == "loop":
                a = self.env.get(st[1])
                if a is None:
                    raise Bad("moved")
                d = self.data(a)
                d[:] = [st[2]] * len(d)
                if st[3]:
                    raise Bad("outside")
            elif op == "if":
                t = {"c": self.v["c"], "i < n": self.v["i"] < self.v["n"], "n < m": self.v["n"] < self.v["m"]}[st[1]]
                self.body(st[2] if t else st[3])

    def go(self, b):
        try:
            self.body(b)
        except Leave:
            pass
        if any(d is not None for d in self.heap):
            raise Bad("leak")
        return self.acc


def judge(body):
    for n, m, i, c in itertools.product((0, 1, 2, 3), (0, 1, 2, 3), (0, 1, 2, 3), (True, False)):
        for fail in (0, 1, 2, 4, 8):
            try:
                Run(n, m, i, c, fail).go(body)
            except Bad as e:
                return str(e)
    return None


INPUTS = ((3, 1, 2, True), (1, 3, 1, False), (0, 0, 0, True), (2, 2, 1, False))


def source(body, safe):
    text = HEAD + f"fn end(t: Text) -> unit {{ let Text {{ data, used }} = t; release_heap(data) }}\n"
    text += "fn f(o: ref<write,u32>, n: usize, m: usize, i: usize, c: bool) -> unit {\n"
    text += "\n".join(emit(body)) + "\n    unit\n}\nfn main() -> unit {\n"
    for k, (n, m, i, c) in enumerate(INPUTS):
        text += f"    let g{k} = u32(0);\n    loan_write(g{k}) {{ |o| f(o, usize({n}), usize({m}), usize({i}), {'true' if c else 'false'}) }};\n"
        if safe:
            text += f"    let v{k} = g{k};\n    assert(v{k} == u32({Run(n, m, i, c, 0).go(body)}));\n"
    return text + "    unit\n}\n"


def one(job):
    compiler, seed, native, save = job
    body = Gen(seed).program()
    why = judge(body)
    text = source(body, why is None)
    with tempfile.TemporaryDirectory() as d:
        path = f"{d}/p.nl"
        open(path, "w").write(text)
        try:
            q = subprocess.run([compiler, path], capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            return seed, why, "TIMEOUT", text
        err = q.stderr.decode()
        code = err[err.find("[") + 1:err.find("]")] if q.returncode else "ACCEPT"
        if "internal" in err or q.returncode not in (0, 3):
            code = "CRASH " + code
        if q.returncode == 0 and native:
            open(f"{d}/p.c", "wb").write(q.stdout)
            g = subprocess.run(["gcc-14", "-std=c17", "-O1", "-w", "-fsanitize=address,undefined",
                                "-fno-sanitize-recover=all", f"{d}/p.c", "-o", f"{d}/p"], capture_output=True)
            x = subprocess.run([f"{d}/p"], capture_output=True) if not g.returncode else g
            if x.returncode:
                code = "WRONG"
    if save and (code in ("WRONG", "TIMEOUT") or code.startswith("CRASH") or (code == "ACCEPT" and why)):
        open(f"{save}/{seed}.nl", "w").write(f"// {why} {code}\n{text}")
    return seed, why, code, text


def main():
    compiler, start, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    save = sys.argv[sys.argv.index("--save") + 1] if "--save" in sys.argv else None
    if save:
        os.makedirs(save, exist_ok=True)
    table = collections.defaultdict(collections.Counter)
    example = {}
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as e:
        for seed, why, code, _ in e.map(one, ((compiler, s, "--native" in sys.argv, save) for s in range(start, start + count))):
            table[why or "safe"][code] += 1
            example.setdefault((why, code), seed)
    for why in table:
        print(why, dict(table[why].most_common()))
    print("FALSE ACCEPTANCE", sum(table[w]["ACCEPT"] + table[w]["WRONG"] for w in table if w != "safe"),
          "WRONG", table["safe"]["WRONG"])
    print({f"{w}/{c}": s for (w, c), s in example.items()})


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "show":
        body = Gen(int(sys.argv[2])).program()
        print("//", judge(body))
        print(source(body, judge(body) is None))
    else:
        main()

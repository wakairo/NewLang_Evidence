"""Every way to write the four contracts of a function that can fail.

A cell is (contract, payload, container, via, exit, taken).  The expected
order of allocations and releases is written by hand for each contract in
TRACES; it does not depend on how the cell is written.
"""
from itertools import product as cross

CONTRACTS = ("consumes", "returns", "creates", "borrows")
PAYLOADS = ("array", "pack")
CONTAINERS = ("option", "sum")
VIAS = ("direct", "relay", "rebuild")
EXITS = ("end", "return")
TAKEN = ("spot", "local", "param", "join", "late")

H = "HeapArray<u8>"
# Each run: try(true) then try(false).  A second array `b` tells who releases.
TRACES = {
    # The callee releases `a`, before the caller releases `b`.
    "consumes": {0: "A1 A2 F1 F2 A3 A4 F3 F4", 1: "N1 A2 A3 F2 F3",
                 2: "A1 N2 F1 A3 A4 F3 F4", 3: "A1 A2 F1 F2 N3", 4: "A1 A2 F1 F2 A3 N4 F3"},
    # Refused: the caller has `a` again and releases it after `b`.
    "returns": {0: "A1 A2 F1 F2 A3 A4 F4 F3", 1: "N1 A2 A3 F3 F2",
                2: "A1 N2 F1 A3 A4 F4 F3", 3: "A1 A2 F1 F2 N3", 4: "A1 A2 F1 F2 A3 N4 F3"},
    # `b` first, then the new one; try(false) makes nothing.
    "creates": {0: "A1 A2 F1 F2 A3 F3", 1: "N1 A2 F2", 2: "A1 N2 F1 A3 F3", 3: "A1 A2 F1 F2 N3"},
    # The caller keeps `a` in both.
    "borrows": {0: "A1 A2 F2 F1 A3 A4 F4 F3", 1: "N1 A2 A3 F3 F2",
                2: "A1 N2 F1 A3 A4 F4 F3", 3: "A1 A2 F2 F1 N3", 4: "A1 A2 F2 F1 A3 N4 F3"},
}


def take(name, undo="", fail="unit"):
    return (f"let {name} = match try_heap_array<u8>(usize(3)) "
            f"{{ None => {{ {undo}return {fail}; }}, Some(got) => {{ got }}, }};")


class Words:
    """The spelling of one payload in one container."""

    def __init__(self, contract, payload, container):
        self.owner = H if payload == "array" else "Pack"
        self.decls = "" if payload == "array" else (
            f"struct Pack {{ data: {H}, used: usize }}\n"
            "fn free_pack(p: Pack) -> unit { let Pack { data, used } = p; release_heap(data) }\n"
            "fn wrap(a: HeapArray<u8>) -> Pack { Pack { data: a, used: usize(1) } }\n")
        self.free = "release_heap" if payload == "array" else "free_pack"
        self.payload = payload
        inner = {"consumes": "u32", "returns": self.owner, "creates": self.owner,
                 "borrows": "u8"}[contract]
        if container == "option":
            self.sum = f"Option<{inner}>"
            self.empty, self.full = "None", "Some"
        else:
            self.sum = "Answer"
            self.empty, self.full = "Bare", "With"
            self.decls += f"sum Answer {{ Bare, With({inner}), }}\n"

    def none(self):
        return f"{self.sum}::{self.empty}"

    def some(self, value):
        return f"{self.sum}::{self.full}({value})"

    def peek(self, name):
        if self.payload == "array":
            return f"loan_read({name}) {{ |r| let s = array_span(r); if (usize(0) < len(s)) {{ read(element(s, usize(0))) }} else {{ u8(99) }} }}"
        return (f"loan_read({name}) {{ |r| let s = array_span(r@data); if (usize(0) < len(s)) "
                f"{{ read(element(s, usize(0))) }} else {{ u8(99) }} }}")

    def made(self, name):
        return name if self.payload == "array" else f"wrap({name})"


def callee(w, contract, exit):
    none, some, free, T = w.none(), w.some, w.free, w.owner
    if contract == "consumes":
        head = f"fn act(a: {T}, ok: bool) -> {w.sum} {{\n"
        if exit == "end":
            return head + f"    {free}(a);\n    if (ok) {{ {some('u32(9)')} }} else {{ {none} }}\n}}\n"
        return head + (f"    if (ok) {{ unit }} else {{ {free}(a); return {none}; }};\n"
                       f"    {free}(a);\n    {some('u32(9)')}\n}}\n")
    if contract == "returns":
        head = f"fn act(a: {T}, ok: bool) -> {w.sum} {{\n"
        if exit == "end":
            return head + f"    if (ok) {{ {free}(a); {none} }} else {{ {some('a')} }}\n}}\n"
        return head + (f"    if (ok) {{ unit }} else {{ return {some('a')}; }};\n"
                       f"    {free}(a);\n    {none}\n}}\n")
    if contract == "creates":
        head = f"fn act(ok: bool) -> {w.sum} {{\n"
        put = "loan_write(got) { |r| let s = array_span(r); if (usize(0) < len(s)) { store(element(s, usize(0)), u8(7)) } else { unit } }; "
        if exit == "end":
            return head + (f"    if (ok) {{\n        match try_heap_array<u8>(usize(3)) {{\n"
                           f"            None => {{ {none} }},\n"
                           f"            Some(got) => {{ {put}{some(w.made('got'))} }},\n        }}\n"
                           f"    }} else {{ {none} }}\n}}\n")
        return head + (f"    if (ok) {{ unit }} else {{ return {none}; }};\n    "
                       + take("got", fail=none) + f"\n    {put}\n    {some(w.made('got'))}\n}}\n")
    view = "s: span<read,u8>" if w.payload == "array" else "p: ref<read,Pack>"
    span = "" if w.payload == "array" else "    let s = array_span(p@data);\n"
    head = f"fn act({view}, ok: bool) -> {w.sum} {{\n{span}"
    got = "if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(99) }"
    if exit == "end":
        return head + f"    if (ok) {{ {some(got)} }} else {{ {none} }}\n}}\n"
    return head + f"    if (ok) {{ unit }} else {{ return {none}; }};\n    let v = {got};\n    {some('v')}\n}}\n"


def middle(w, contract, via):
    if via == "direct":
        return "", "act"
    if contract == "creates":
        formal, actual = "", ""
    elif contract == "borrows":
        formal, actual = (("s: span<read,u8>, ", "s, ") if w.payload == "array"
                          else ("p: ref<read,Pack>, ", "p, "))
    else:
        formal, actual = f"a: {w.owner}, ", "a, "
    call = f"act({actual}ok)"
    body = call if via == "relay" else (
        f"match {call} {{ {w.empty} => {{ {w.none()} }}, {w.full}(k) => {{ {w.some('k')} }}, }}")
    return f"fn pass({formal}ok: bool) -> {w.sum} {{\n    {body}\n}}\n", "pass"


def caller(w, contract, name, taken):
    lines = []
    owner = contract in ("consumes", "returns", "borrows")
    if owner:
        lines += [take("a"),
                  "loan_write(a) { |r| let s = array_span(r); if (usize(0) < len(s)) { store(element(s, usize(0)), u8(7)) } else { unit } };"]
        lines += [take("b", "release_heap(a); ")]
        if w.payload == "pack":
            lines += ["let q = wrap(a);"]
    else:
        lines += [take("b")]
    held = "a" if w.payload == "array" else "q"

    def call(ok):
        if contract == "creates":
            return f"{name}({ok})"
        if contract == "borrows":
            return f"loan_read({held}) {{ |r| {name}({'array_span(r)' if w.payload == 'array' else 'r'}, {ok}) }}"
        return f"{name}({held}, {ok})"

    after = f" {w.free}({held});" if contract == "borrows" else ""
    helper = ""
    # What each arm does.  `b` is released first in the arms.
    if contract == "consumes":
        bare = "release_heap(b); if (ok) { assert(false) } else { unit };"
        full = "release_heap(b); assert(ok); assert(k == u32(9));"
    elif contract == "returns":
        bare = "release_heap(b); assert(ok);"
        full = f"release_heap(b); if (ok) {{ assert(false) }} else {{ unit }}; let v = {w.peek('k')}; assert(v == u8(7)); {w.free}(k);"
    elif contract == "creates":
        bare = "release_heap(b);"
        full = f"release_heap(b); assert(ok); let v = {w.peek('k')}; assert(v == u8(7)); {w.free}(k);"
    else:
        bare = f"release_heap(b); if (ok) {{ assert(false) }} else {{ unit }};{after}"
        full = f"release_heap(b); assert(ok); assert(k == u8(7));{after}"
    arms = f"{w.empty} => {{ {bare} unit }}, {w.full}(k) => {{ {full} unit }},"
    if taken == "spot":
        lines += [f"match {call('ok')} {{ {arms} }}"]
    elif taken == "local":
        lines += [f"let r = {call('ok')};", f"match r {{ {arms} }}"]
    elif taken == "join":
        lines += [f"let r = if (ok) {{ {call('true')} }} else {{ {call('false')} }};",
                  f"match r {{ {arms} }}"]
    elif taken == "param":
        extra = f", {held}: {w.owner}" if contract == "borrows" else ""
        helper = f"fn settle(r: {w.sum}, b: {H}{extra}, ok: bool) -> unit {{\n    match r {{ {arms} }}\n}}\n"
        lines += [f"let r = {call('ok')};",
                  f"settle(r, b{', ' + held if contract == 'borrows' else ''}, ok)"]
    else:
        stop = bare + " return unit;"
        rest = full
        lines += [f"let r = {call('ok')};",
                  f"let k = match r {{ {w.empty} => {{ {stop} }}, {w.full}(g) => {{ g }}, }};", rest + " unit"]
    return helper + "fn attempt(ok: bool) -> unit {\n" + "".join(f"    {l}\n" for l in lines) + "}\n"


MAIN = "fn main() -> unit {\n    attempt(true);\n    attempt(false)\n}\n"


def program(contract, payload, container, via, exit, taken):
    w = Words(contract, payload, container)
    mid, name = middle(w, contract, via)
    return (w.decls + callee(w, contract, exit) + mid + caller(w, contract, name, taken) + MAIN)


def cells():
    return list(cross(CONTRACTS, PAYLOADS, CONTAINERS, VIAS, EXITS, TAKEN))

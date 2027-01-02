#!/usr/bin/env python3
"""The cases that were fixed before the tool ran (#2677). usage: fixed.py NEWLANGC OUTDIR. Prints BAD where an old ground goes on."""
import contextlib, io, json, os, shutil, stat, sys
import assurance as A
cc, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); n = [0, 0]
def put(name, t): p = f"{out}/{name}"; open(p, "w").write(t); return p
def case(name, old, new, want, before=("check", ["x"]), after=("check", ["x"]), comp=None):
    """want: {(function, guarantee or ground): the answers that are right}; "*" is every row."""
    H = lambda c, w: [put(f"{w}-{i}.h", x) for i, x in enumerate(c)]
    O = A.record(cc, put("old.nl", old), before[0], H(before[1], "a")); N = A.record(comp or cc, put("new.nl", new), after[0], H(after[1], "a")); D = A.diff(O, N); n[0] += 1
    if not O["accepted"]: n[1] += 1; print("BAD case", name, O["refused"]); return
    if D["accepted"]:                                               # every row that has to be looked at is told once, and what waits waits for one of them
        D["work"] = A.work(O, D, N); told = [r[0] for w in D["work"] for r in w[3]]; own = [r["id"] for r in D["rows"] if r["own"] != "same" and r["ground"] != "static"]
        if sorted(told) != sorted(own) or not own and any(r["after"] not in ("continues", "same behaviour") for r in D["rows"] if r["own"] == "same"): n[1] += 1; print("BAD work", name)
        with contextlib.redirect_stdout(io.StringIO()): A.show(D, N)
    for (f, g), ok in want.items():
        rows = [r for r in D["rows"] + D["lost"] if f in ("*", r["function"]) and g in ("*", r["guarantee"], r["ground"])]
        wrong = [(r["id"], r["ground"], r["after"]) for r in rows if (r["after"] if r["guarantee"] != "answer" else {"continues": "an answer never continues", "same behaviour": "continues"}.get(r["after"], r["after"])) not in ok.split("|")]
        if not rows or wrong: n[1] += 1; print("BAD", name, (f, g), wrong or "no such row")
NOT = "reestablished|expired|unknown"; C = "struct Claim { data: HeapArray<u8>, seal: u8 }\n"
SHUT = "fn shut(c: Claim) -> u8 { let Claim { data, seal } = c; release_heap(data); seal }\n"
ONE = "fn choose(a: Claim, b: Claim, p: bool) -> Claim { let x = shut(b); a }\n"; SWAP = "fn choose(b: Claim, a: Claim, p: bool) -> Claim { let x = shut(b); a }\n"
WORK = "fn work(h: HeapArray<u8>, g: HeapArray<u8>, p: bool) -> u8 { let a = Claim { data: h, seal: u8(5) }; let b = Claim { data: g, seal: u8(6) }; let k = choose(a, b, p); let n = shut(k); n + u8(200) }\n"
case("the parameters change names", C + SHUT + ONE + WORK, C + SHUT + SWAP + WORK, {("choose", "*"): NOT, ("work", "*"): NOT, ("shut", "static"): "continues", ("shut", "answer"): "unknown"})
case("a comment", C + SHUT + ONE + WORK, "// x\n" + C + SHUT + ONE.replace("{ let", "{ // y\n let") + WORK, {("*", "*"): "continues"})
SUB = "fn low(x: u8) -> u8 { assert(x < u8(100)); x + u8(100) }\nfn use(x: u8) -> u8 { low(x % u8(50)) }\nfn apart(y: u8) -> u8 { y / u8(2) }\n"
case("contracts=assume", SUB, SUB, {("*", "*"): NOT}, after=("assume", ["x"]))
case("contracts=check again", SUB, SUB, {("*", "*"): NOT}, before=("assume", ["x"]))
case("a caller changes before an assert", SUB, SUB.replace("u8(50)", "u8(60)"), {("low", "stop"): NOT, ("low", "static"): "continues", ("use", "*"): NOT, ("apart", "*"): "continues"})
case("the same under assume", SUB, SUB.replace("u8(50)", "u8(60)"), {("low", "*"): "expired|continues", ("low", "stop"): "expired", ("low", "arithmetic"): "expired", ("apart", "*"): "continues"}, ("assume", ["x"]), ("assume", ["x"]))
other = f"{out}/newlangc-other"; shutil.copy(cc, other); open(other, "ab").write(b"\0"); os.chmod(other, os.stat(other).st_mode | stat.S_IXUSR)
case("another compiler", SUB, SUB, {("*", "*"): NOT}, comp=other)
EXT = "unchecked extern(c) fn outside(a: ref<write,u8>) -> u8;\nfn call(a: ref<write,u8>) -> u8 { outside(a) }\nfn apart(y: u8) -> u8 { y / u8(2) }\nexport(c) fn in(nonnull a: ref<write,u8>) -> u8 { call(a) }\n"
case("C keeps its promises", EXT, EXT, {("*", "*"): "continues"})
case("C promises something else", EXT, EXT, {("outside", "*"): "expired|reestablished|unknown", ("call", "*"): "expired|reestablished|unknown", ("in", "*"): "expired|reestablished|unknown", ("apart", "*"): "continues"}, after=("check", ["y"]))
case("nobody tells what C promises", EXT, EXT, {("outside", "*"): "unknown|expired", ("call", "*"): "unknown|expired", ("in", "*"): "unknown|expired", ("apart", "*"): "continues"}, after=("check", []))
case("a second promise", EXT, EXT, {("outside", "*"): NOT, ("call", "*"): NOT, ("in", "*"): NOT, ("apart", "*"): "continues"}, after=("check", ["x", "y"]))
case("refused", SUB, SUB.replace("u8(50)", "u8(0)"), {("*", "*"): "unknown"})
TYPE = "struct P { i: u8, j: u8 }\nfn sum(p: P) -> u8 { let P { i, j } = p; if (i < u8(9)) { i } else { j } }\nfn apart(y: u8) -> u8 { y / u8(2) }\n"
case("the fields change places", TYPE, TYPE.replace("i: u8, j: u8", "j: u8, i: u8"), {("sum", "*"): NOT, ("apart", "*"): "continues"})
TWO = "fn one(x: u8) -> u8 { x / u8(2) }\nfn two(x: u8) -> u8 { x / u8(3) }\nfn use(x: u8) -> u8 { one(x) }\n"
case("two functions change names", TWO, TWO.replace("fn one", "fn t").replace("fn two", "fn one").replace("fn t", "fn two"), {("use", "answer"): NOT, ("one", "*"): NOT, ("two", "*"): NOT})
LOOP = "fn run(n: u8) -> u8 { loop (i = u8(0)) { if (i < n) { continue(step(i)); } else { break i; } } }\nfn step(i: u8) -> u8 { i / u8(2) }\n"
case("a loop that goes by another function", LOOP, LOOP.replace("i / u8(2)", "i / u8(3)"), {("run", "stop"): NOT, ("run", "answer"): NOT})
# what T and F found
STATE = "export(c) fn init(nonnull n: ref<write,usize>) -> unit { store(n, usize(4)); }\nexport(c) fn at(nonnull n: ref<read,usize>, nonnull a: ref<read,Array<u8,8>>) -> u8 { let i = read(n); assert(i < usize(8)); read(element(array_span(a), i)) }\nfn apart(y: u8) -> u8 { y / u8(2) }\n"
case("two entries that C connects", STATE, STATE.replace("usize(4)", "usize(40)"), {("at", "stop"): "expired", ("apart", "*"): "continues"})
case("the same under assume", STATE, STATE.replace("usize(4)", "usize(40)"), {("at", "*"): "expired|continues", ("at", "stop"): "expired", ("at", "access"): "expired"}, ("assume", ["x"]), ("assume", ["x"]))
case("a parameter with the name of a word", "export(c) fn f(nonnull a: ref<read,u8>, read: u8) -> u8 { read }\n", "export(c) fn f(nonnull a: ref<write,u8>, write: u8) -> u8 { write }\n", {("f", "boundary"): NOT})
case("a parameter with the name that C knows", "unchecked extern(c, good) fn e(good: u8) -> u8;\nfn g(x: u8) -> u8 { e(x) }\n", "unchecked extern(c, evil) fn e(evil: u8) -> u8;\nfn g(x: u8) -> u8 { e(x) }\n", {("e", "*"): NOT, ("g", "*"): NOT})
case("a parameter with the name of a kind in the summary", "fn g(apart: ref<write,u8>, d: ref<read,u8>) -> u8 { store(apart, read(d)); u8(1) }\nfn u(a: ref<write,u8>, d: ref<read,u8>) -> u8 { g(a, d) }\n", "fn g(place: ref<write,u8>, d: ref<read,u8>) -> u8 { store(place, read(d)); u8(1) }\nfn u(a: ref<write,u8>, d: ref<read,u8>) -> u8 { g(a, d) }\n", {("*", "*"): "continues"})
ABOVE = "fn low(x: u8) -> u8 { x / u8(2) }\nfn guard(x: u8) -> u8 { assert(x < u8(9)); x }\nfn main() -> u8 { let a = guard(u8(3)); low(a) }\n"
case("an assert that runs before, under assume", ABOVE, ABOVE.replace("u8(3)", "u8(200)"), {("low", "*"): "expired|continues", ("low", "static"): "expired"}, ("assume", ["x"]), ("assume", ["x"]))
LEVEL = "unchecked extern(c) fn level(k: u8) -> u8;\nfn safe(k: u8) -> u8 { let v = level(k); v % u8(8) }\nfn told(k: u8) -> u8 { let v = level(k); assert(v < u8(8)); v }\nfn pick(x: u8) -> u8 { let t = Array<u8,8> { u8(2), u8(7), u8(1), u8(8), u8(2), u8(8), u8(1), u8(8) }; loan_read(t) { |q| read(element(array_span(q), usize(safe(x)))) } }\nexport(c) fn go(x: u8) -> usize { usize(pick(x)) + usize(told(x)) }\n"
case("another function with the same summary", LEVEL, LEVEL.replace("usize(safe(x))", "usize(told(x))"), {("pick", "*"): NOT})
case("two functions with the same summary change names", LEVEL, LEVEL.replace("fn safe", "fn t").replace("fn told", "fn safe").replace("fn t(", "fn told("), {("pick", "*"): NOT, ("go", "*"): NOT})
EVEN = "fn a(x: u8) -> u8 { x % u8(8) }\nfn b(x: u8) -> u8 { u8(7) - x % u8(8) }\nfn use(x: u8) -> u8 { a(x) + a(x) + b(x) }\n"
case("one of two calls goes elsewhere", EVEN, EVEN.replace("a(x) + a(x) +", "a(x) + b(x) +"), {("use", "*"): NOT})
case("the two change names, without any premise", EVEN, EVEN.replace("fn a", "fn t").replace("fn b", "fn a").replace("fn t", "fn b"), {("use", "*"): NOT})
case("the two change names everywhere", EVEN, EVEN.replace("fn a", "fn t").replace("fn b", "fn a").replace("fn t", "fn b").replace("a(x) + a(x) + b(x)", "b(x) + b(x) + a(x)"), {("use", "*"): "continues|reestablished"})
case("nobody tells what C promises, and an assert rests on it", LEVEL, LEVEL, {("told", "stop"): "unknown", ("go", "answer"): "unknown"}, ("check", []), ("check", []))
R = A.record(cc, put("old.nl", LEVEL), "check", [put("x.h", "x")]); n[0] += 1
for f, g, w in (("told", "stop", "level/0/extern"), ("pick", "access", "level/0/extern")):
    for r in R["rows"]:
        if r["function"] == f and r["guarantee"] == g and w not in r["premises"]: n[1] += 1; print("BAD premise", r["id"], "does not name", w)
T = put("one.c", "1"); n[0] += 1; D = A.diff(A.record(cc, put("old.nl", TWO), "check", [T], None, ["gcc", "14"]), A.record(cc, put("new.nl", TWO), "check", [T], None, ["gcc", "15"]))
if any(r["after"] == "continues" for r in D["rows"]): n[1] += 1; print("BAD another C compiler")
OWN = "unchecked extern(c) fn put(n: usize) -> unit;\nexport(c) fn c() -> unit { put(usize(4)) }\n"
case("a function with the name c", OWN, OWN.replace("usize(4)", "usize(5)"), {("c", "answer"): "expired", ("put", "*"): "continues"})
# what an assert goes by
NEVER = "fn half(x: u8) -> u8 { assert(x != u8(9)); x / u8(2) }\nfn also(x: u8) -> u8 { x / u8(4) }\nfn apart(x: u8) -> u8 { x % u8(3) }\nexport(c) fn go(x: u8) -> u8 { let w = half(u8(9)); let v = x; assert(v < u8(4)); let z = apart(x); w }\n"
case("a call that never came back comes back now", NEVER, NEVER.replace("half(u8(9))", "half(u8(8))"), {("go", "stop"): "expired"})
case("the same, below", NEVER, NEVER.replace("x != u8(9)", "x != u8(8)"), {("go", "stop"): "expired"})
case("a value that no assert looks at", NEVER, NEVER.replace("x % u8(3)", "x % u8(4)"), {("go", "stop"): "continues", ("half", "stop"): "continues", ("go", "answer"): "expired"})
TWICE = "fn end(x: u8) -> u8 { assert(x != u8(9)); x }\nfn see(x: u8, y: u8) -> u8 { assert(x < u8(4)); let w = end(y); w }\nexport(c) fn go(x: u8) -> u8 { let a = see(u8(1), u8(9)); let b = see(u8(7), u8(1)); a }\n"
case("the first of two calls never came back", TWICE, TWICE.replace("x != u8(9)", "x != u8(8)"), {("see", "stop"): "expired"})
BOX = "fn low(x: u8) -> u8 { x % u8(4) }\nexport(c) fn go(x: u8) -> u8 { let b = u8(1); loan_write(b) { |s| store(s, low(x)) }; assert(b < u8(4)); b }\n"
case("a local that is written", BOX, BOX.replace("u8(4) }\nexport", "u8(5) }\nexport"), {("go", "stop"): "expired"})
RANGE = "fn low(x: u8) -> u8 { x % u8(4) }\nfn high(x: u8) -> u8 { x / u8(4) }\nexport(c) fn go(x: u8) -> u8 { let a = low(x); let b = high(x); let c = a; assert(c < u8(4)); b }\n"
case("a value on its way through locals", RANGE, RANGE.replace("x % u8(4)", "x % u8(5)"), {("go", "stop"): "expired"})
case("a value that does not go there", RANGE, RANGE.replace("x / u8(4)", "x / u8(5)"), {("go", "stop"): "continues", ("low", "*"): "continues", ("go", "answer"): "expired"})
case("a type that only has another name", TYPE, TYPE.replace("P", "Pair"), {("*", "*"): "continues"})
TWIN = "struct P { i: u8 }\nstruct Q { i: u8 }\nfn f(p: P, q: Q) -> u8 { let P { i: a } = p; let Q { i: b } = q; a / u8(2) }\n"
case("two types of one shape change places", TWIN, TWIN.replace("p: P, q: Q", "q: Q, p: P"), {("f", "*"): NOT})
GATE = "fn gate(x: u8) -> u8 { x / u8(4) }\nexport(c) fn go(x: u8, y: u8) -> u8 { if (gate(x) < u8(2)) { assert(y < u8(9)); y } else { u8(0) } }\n"
case("the condition on the way to an assert", GATE, GATE.replace("x / u8(4)", "x / u8(5)"), {("go", "stop"): "expired"})
GIVEN = "fn mod(x: u8) -> u8 { x % u8(4) }\nfn in(x: u8) -> u8 { assert(x < u8(4)); x }\nexport(c) fn go(x: u8) -> u8 { let a = mod(x); in(a) }\n"
case("an argument that is made above", GIVEN, GIVEN.replace("x % u8(4)", "x % u8(5)"), {("in", "stop"): "expired", ("in", "answer"): "continues|expired"})
KEEPS = "unchecked extern(c) fn next(k: u8) -> u8;\nexport(c) fn feed(k: u8) -> u8 { next(k / u8(2)) }\nexport(c) fn go(x: u8) -> u8 { let v = next(x); assert(v < u8(8)); v }\n"
case("C keeps what another entry gave it", KEEPS, KEEPS.replace("k / u8(2)", "k / u8(3)"), {("go", "stop"): "expired"})
STORE = "fn get(n: ref<read,u8>) -> u8 { read(n) }\nexport(c) fn init(nonnull n: ref<write,u8>) -> unit { store(n, u8(4)); }\nexport(c) fn go(nonnull n: ref<read,u8>) -> u8 { let v = get(n); assert(v < u8(8)); v }\n"
case("memory that another entry wrote, read by a function", STORE, STORE.replace("u8(4)", "u8(40)"), {("go", "stop"): "expired"})
CALLED = "fn stop(x: u8) -> u8 { assert(x < u8(4)); x }\nexport(c) fn go() -> u8 { stop(u8(9)) }\nexport(c) fn apart(y: u8) -> u8 { assert(y < u8(4)); y }\n"
for m in ("check", "assume"):
    case("C promised never to call an entry, " + m, CALLED, CALLED, {("stop", "stop"): "expired", ("apart", "stop"): "continues"} if m == "check" else {("stop", "stop"): "expired"}, (m, ["go: C never calls this.\n"]), (m, ["go: C may call this at any time.\n"]))
def told(text, *names):
    """A contract with lines for single functions."""
    return ("check", [text])
# what the parts of a type mean is told by those that put something into it
PART = "struct T { all: u8, n: u8 }\nfn new(all: u8) -> T { T { all: all, n: u8(0) } }\nfn bump(t: ref<write,T>) -> unit { store(t@n, %s); }\nfn raw(t: ref<read,T>) -> u8 { read(t@n) }\nfn by(t: ref<read,T>) -> u8 { raw(t) }\nfn wide(t: ref<write,T>) -> unit { store(t@all, u8(9)); }\nfn apart(y: u8) -> u8 { y / u8(2) }\n"
P1 = PART % "u8(1)"
case("a field gets something else", P1, PART % "u8(2)", {("raw", "answer"): "unknown", ("by", "answer"): "unknown", ("wide", "answer"): "unknown", ("raw", "static"): "continues", ("wide", "static"): "continues", ("apart", "*"): "continues", ("bump", "answer"): "expired"})
case("a new value starts otherwise", P1, P1.replace("n: u8(0)", "n: all"), {("raw", "answer"): "unknown", ("bump", "answer"): "unknown", ("apart", "*"): "continues"})
case("one that puts something in is gone", P1, P1.replace("fn wide(t: ref<write,T>) -> unit { store(t@all, u8(9)); }\n", ""), {("raw", "answer"): "unknown", ("apart", "*"): "continues"})
case("one more puts something in", P1, P1 + "fn more(t: ref<write,T>) -> unit { store(t@n, u8(7)); }\n", {("raw", "answer"): "unknown", ("apart", "*"): "continues"})
case("one that only reads changes", P1, P1 + "fn twice(t: ref<read,T>) -> u8 { read(t@n) / u8(2) }\n", {("raw", "*"): "continues", ("bump", "*"): "continues"})
case("those that put something in only change names", P1, P1.replace("bump", "jump"), {("raw", "*"): "continues", ("jump", "*"): "continues"})
VIA = "struct T { all: u8, n: u8 }\nfn set(p: ref<write,u8>, x: u8) -> unit { store(p, %s); }\nfn bump(t: ref<write,T>) -> unit { set(t@n, u8(4)) }\nfn raw(t: ref<read,T>) -> u8 { read(t@n) }\n"
case("a field gets something else through another function", VIA % "x", VIA % "x / u8(2)", {("raw", "answer"): "unknown", ("raw", "static"): "continues"})
KIND = "sum S { Held(u8), Gone }\nfn make(x: u8) -> S { S::Held(%s) }\nfn look(s: S) -> u8 { match s { Held(v) => { v }, Gone => { u8(0) }, } }\nfn apart(y: u8) -> u8 { y / u8(2) }\n"
case("a case of a sum holds something else", KIND % "x", KIND % "x / u8(2)", {("look", "answer"): "unknown", ("look", "static"): "continues", ("apart", "*"): "continues"})
CPUTS = "struct T { all: u8, n: u8 }\nunchecked extern(c) fn fill(p: ref<write,u8>) -> unit;\nfn put(t: ref<write,T>) -> unit { fill(t@n) }\nfn raw(t: ref<read,T>) -> u8 { read(t@n) }\n"
case("C puts something else in", CPUTS, CPUTS, {("raw", "answer"): "unknown"}, told("fill: n is the length\n"), told("fill: n is the room\n"))
HAND = "struct T { all: u8, n: u8 }\nfn mk(all: u8, n: u8) -> T { T { all: all, n: n } }\nfn mid(n: u8) -> T { mk(u8(4), n) }\nfn open(k: u8) -> T { mid(%s) }\nfn raw(t: ref<read,T>) -> u8 { read(t@n) }\nfn apart(y: u8) -> u8 { y / u8(2) }\n"
case("what is handed down to the one that puts it in", HAND % "k % u8(5)", HAND % "u8(4) - k % u8(5)", {("raw", "answer"): "unknown", ("mk", "answer"): "unknown", ("raw", "static"): "continues", ("apart", "*"): "continues"})
KEPT = "struct T { all: u8, n: u8 }\nunchecked extern(c) fn give(x: u8) -> unit;\nunchecked extern(c) fn back() -> u8;\nexport(c) fn first(k: u8) -> unit { give(%s) }\nexport(c) fn then() -> u8 { let t = T { all: u8(4), n: back() }; loan_read(t) { |r| raw(r) } }\nfn raw(t: ref<read,T>) -> u8 { read(t@n) }\nfn apart(y: u8) -> u8 { y / u8(2) }\n"
case("what C keeps in between and gives back", KEPT % "k % u8(5)", KEPT % "u8(4) - k % u8(5)", {("raw", "answer"): "unknown", ("raw", "static"): "continues", ("apart", "answer"): "continues"})
PLACE = "struct T { all: u8, n: u8 }\nexport(c) fn first(nonnull p: ref<write,u8>, k: u8) -> unit { store(p, %s); }\nexport(c) fn then(nonnull p: ref<read,u8>) -> u8 { let t = T { all: u8(4), n: read(p) }; loan_read(t) { |r| raw(r) } }\nfn raw(t: ref<read,T>) -> u8 { read(t@n) }\n"
case("what waits in a place of C", PLACE % "k % u8(5)", PLACE % "u8(4) - k % u8(5)", {("raw", "answer"): "unknown", ("raw", "static"): "continues"})
ENTRY = "struct T { all: u8, n: u8 }\nfn raw(t: T) -> u8 { let T { all, n } = t; n }\nexport(c) fn go(k: u8) -> u8 { raw(T { all: u8(9), n: k }) }\nfn apart(y: u8) -> u8 { y / u8(2) }\n"
case("C gives something else to an entry that makes one", ENTRY, ENTRY, {("raw", "answer"): "unknown", ("apart", "*"): "continues"}, told("go: k is the length\n"), told("go: k is the room\n"))
OTHER = "struct P { i: u8 }\nstruct Q { i: u8 }\nfn f(p: P) -> P { p }\nfn g(q: Q) -> Q { q }\n"
case("a type of the same shape takes the place", OTHER, OTHER.replace("(p: P) -> P", "(p: Q) -> Q"), {("f", "*"): NOT, ("g", "*"): "continues"})
case("the same one level down", "struct O { in: P }\n" + OTHER + "fn h(o: O) -> O { o }\n", "struct O { in: Q }\n" + OTHER + "fn h(o: O) -> O { o }\n", {("h", "*"): NOT, ("f", "*"): "continues"})
PROMISE = "unchecked extern(c) fn a(x: u8) -> u8;\nunchecked extern(c) fn b(x: u8) -> u8;\nfn one(x: u8) -> u8 { let v = a(x); assert(v < u8(4)); v }\nfn two(x: u8) -> u8 { let v = b(x); assert(v < u8(4)); v }\n"
case("a promise of another function", PROMISE, PROMISE, {("one", "*"): "continues", ("a", "*"): "continues", ("two", "*"): NOT, ("b", "*"): "expired"}, told("a: below 4\nb: below 4\n"), told("a: below 4\nb: below 5\n"))
case("a promise that names another function", PROMISE, PROMISE, {("one", "stop"): "expired", ("two", "stop"): "expired"}, told("a: below 4\nb: below 4, if a was called\n"), told("a: below 4\nb: below 5, if a was called\n"))
case("a promise for nobody by name", PROMISE, PROMISE, {("one", "stop"): "expired", ("two", "stop"): "expired"}, told("a: below 4\nall is well\n"), told("a: below 4\nall was well\n"))
# proofs from elsewhere
put("claim.txt", "it is x / 3"); F = [dict(path="claim.txt", sha256=A.sha(b"it is x / 3"))]; O = A.record(cc, put("old.nl", TWO), "check", []); pin = lambda f, g: [dict(id=r["id"], pin=r["pin"]) for r in O["rows"] if r["function"] == f and r["guarantee"] == g]
p = put("proofs.json", json.dumps([dict(name="use", files=F, of=pin("use", "answer")), dict(name="two", files=F, of=pin("two", "answer")), dict(name="nothing", files=F, of=[]),
  dict(name="other claim", files=[dict(path="claim.txt", sha256=A.sha(b"below 40"))], of=pin("two", "answer")), dict(name="no file", of=pin("two", "answer")), dict(name="gone", files=[dict(path="gone.txt", sha256=A.sha(b""))], of=pin("two", "answer"))]))
N = A.record(cc, put("new.nl", TWO.replace("x / u8(2)", "x / u8(4)")), "check", []); got = {x["name"]: x["after"] for x in A.proofs(O, A.diff(O, N), N, p)}; n[0] += 1
if got != {"use": "expired", "two": "continues", "nothing": "expired", "other claim": "expired", "no file": "unknown", "gone": "expired"}: n[1] += 1; print("BAD a proof left behind", got)
O = A.record(cc, put("old.nl", P1), "check", []); p = put("proofs.json", json.dumps([dict(name=f, files=F, of=pin(f, "answer")) for f in ("raw", "apart")])); n[0] += 1
got = {x["name"]: x["after"] for t in (PART % "u8(2)",) for N in [A.record(cc, put("new.nl", t), "check", [])] for x in A.proofs(O, A.diff(O, N), N, p)}
N = A.record(cc, put("new.nl", PART % "u8(2)"), "check", []); again = put("again.json", json.dumps([dict(name="raw", files=F, of=[dict(id=r["id"], pin=r["pin"]) for r in N["rows"] if r["function"] == "raw" and r["guarantee"] == "answer"])]))
got["made again"] = A.proofs(O, A.diff(O, N), N, again)[0]["after"]
if got != {"raw": "expired", "apart": "continues", "made again": "continues"}: n[1] += 1; print("BAD a proof that speaks of a field", got)
r = put("record.json", json.dumps(dict(O, contracts="assume"))); n[0] += 1
try: A.load(r); n[1] += 1; print("BAD a record that was changed is taken")
except SystemExit: pass
print(f"{n[0]} cases, {n[1]} wrong")

#!/usr/bin/env python3
"""The cases that were fixed before the tool ran (#2677). usage: fixed.py NEWLANGC OUTDIR. Prints BAD where an old ground goes on."""
import json, os, shutil, stat, sys
import assurance as A
cc, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); n = [0, 0]
def put(name, t): p = f"{out}/{name}"; open(p, "w").write(t); return p
def case(name, old, new, want, before=("check", ["x"]), after=("check", ["x"]), comp=None):
    """want: {(function, guarantee or ground): the answers that are right}; "*" is every row."""
    H = lambda c, w: [put(f"{w}-{i}.h", x) for i, x in enumerate(c)]
    O = A.record(cc, put("old.nl", old), before[0], H(before[1], "a")); N = A.record(comp or cc, put("new.nl", new), after[0], H(after[1], "a")); D = A.diff(O, N); n[0] += 1
    if not O["accepted"]: print("BAD case", name, O["refused"]); return
    for (f, g), ok in want.items():
        rows = [r for r in D["rows"] + D["lost"] if f in ("*", r["function"]) and g in ("*", r["guarantee"], r["ground"])]
        wrong = [(r["id"], r["ground"], r["after"]) for r in rows if r["after"] not in ok.split("|")]
        if not rows or wrong: n[1] += 1; print("BAD", name, (f, g), wrong or "no such row")
NOT = "reestablished|expired|unknown"; C = "struct Claim { data: HeapArray<u8>, seal: u8 }\n"
SHUT = "fn shut(c: Claim) -> u8 { let Claim { data, seal } = c; release_heap(data); seal }\n"
ONE = "fn choose(a: Claim, b: Claim, p: bool) -> Claim { let x = shut(b); a }\n"; SWAP = "fn choose(b: Claim, a: Claim, p: bool) -> Claim { let x = shut(b); a }\n"
WORK = "fn work(h: HeapArray<u8>, g: HeapArray<u8>, p: bool) -> u8 { let a = Claim { data: h, seal: u8(5) }; let b = Claim { data: g, seal: u8(6) }; let k = choose(a, b, p); let n = shut(k); n + u8(200) }\n"
case("the parameters change names", C + SHUT + ONE + WORK, C + SHUT + SWAP + WORK, {("choose", "*"): NOT, ("work", "*"): NOT, ("shut", "*"): "continues"})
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
# proofs from elsewhere
put("claim.txt", "it is x / 3"); F = [dict(path="claim.txt", sha256=A.sha(b"it is x / 3"))]; O = A.record(cc, put("old.nl", TWO), "check", []); pin = lambda f, g: [dict(id=r["id"], pin=r["pin"]) for r in O["rows"] if r["function"] == f and r["guarantee"] == g]
p = put("proofs.json", json.dumps([dict(name="use", files=F, of=pin("use", "answer")), dict(name="two", files=F, of=pin("two", "answer")), dict(name="nothing", files=F, of=[]),
  dict(name="other claim", files=[dict(path="claim.txt", sha256=A.sha(b"below 40"))], of=pin("two", "answer")), dict(name="no file", of=pin("two", "answer")), dict(name="gone", files=[dict(path="gone.txt", sha256=A.sha(b""))], of=pin("two", "answer"))]))
N = A.record(cc, put("new.nl", TWO.replace("x / u8(2)", "x / u8(4)")), "check", []); got = {x["name"]: x["after"] for x in A.proofs(O, A.diff(O, N), N, p)}; n[0] += 1
if got != {"use": "expired", "two": "continues", "nothing": "expired", "other claim": "expired", "no file": "unknown", "gone": "expired"}: n[1] += 1; print("BAD a proof left behind", got)
r = put("record.json", json.dumps(dict(O, contracts="assume"))); n[0] += 1
try: A.load(r); n[1] += 1; print("BAD a record that was changed is taken")
except SystemExit: pass
print(f"{n[0]} cases, {n[1]} wrong")

"""Examples that were added after the tool was written, where mutants.py showed that the fixed ones and truth.py do not look. The same form as examples.py."""
BUMP = "fn bump(n: ref<write,u8>, v: u8) -> unit { store(n, v); }\n"
X = [
 ("a condition that is no longer so", BUMP + "fn up(n: ref<write,u8>, v: u8) -> u8 { if (read(n) < u8(8)) { bump(n, v); let i = read(n); if (i < u8(255)) { i + u8(1) } else { u8(0) } } else { u8(0) } }\n",
  ("if (i < u8(255)) { i + u8(1) } else { u8(0) }", "i + u8(1)"), [("up", "memory", "n", {}, [], ["read(n) < u8(8)", "i <= u8(254)"])], True),
 ("the other arm", "fn f(a: u8, b: u8) -> u8 { if (a < b) { u8(0) } else { if (a < u8(255)) { a + u8(1) } else { a } } }\n",
  ("if (a < u8(255)) { a + u8(1) } else { a }", "a + u8(1)"), [("f", "parameter", "a", {}, ["!{ a < b }"], ["a < b", "a <= u8(254)"])], True),
]

# Track F's examples (f2677/rest at 0c09fa73b): what the first version told wrongly. name, program, what the answer must be.
FAIL = lambda D, k=0: D["failures"][k]
F = [
 ("b1: another argument writes before", 'fn bump(n: ref<write,u8>, x: u8) -> u8 { store(n, x); u8(0) }\nfn two(a: u8, b: u8) -> u8 { b }\nexport(c) fn go(nonnull n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); two(bump(n, x), read(n) + u8(1)) }\nfn main() -> unit { unit }\n', lambda D: not any("== u8(1)" in x for x in FAIL(D)["known"]) and "{ let part = read(n);" in FAIL(D)["next"][-1]["text"]),
 ("a2: the callee writes first", 'fn f(a: u8, n: ref<write,u8>) -> u8 { store(n, u8(200)); a + read(n) }\nexport(c) fn go(nonnull n: ref<write,u8>) -> u8 { store(n, u8(1)); f(u8(100), n) }\nfn main() -> unit { unit }\n', lambda D: [c[2] for c in FAIL(D)["breaks"]["callers"]] == [None]),
 ("c1: what is handed down was written by the argument before", 'fn bump(n: ref<write,u8>, x: u8) -> u8 { store(n, x); u8(0) }\nfn low(x: u8) -> u8 { x + u8(1) }\nfn two(a: u8, b: u8) -> u8 { b }\nexport(c) fn go(nonnull n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); two(bump(n, x), low(read(n))) }\nfn main() -> unit { unit }\n', lambda D: [c[2] for c in FAIL(D)["breaks"]["callers"]] == [False]),
 ("c3: written after the arms", 'export(c) fn go(nonnull n: ref<write,u8>, c: bool, x: u8) -> u8 { store(n, u8(1)); let k = if (c) { u8(9) } else { u8(100) }; store(n, x); k + read(n) }\nfn main() -> unit { unit }\n', lambda D: not any(a[2] for a in FAIL(D)["breaks"]["arms"])),
 ("a5: the left of &&", 'fn low(x: u8) -> u8 { x + u8(155) }\nexport(c) fn go(x: u8) -> u8 { if (x < u8(8) && low(x) > u8(1)) { u8(1) } else { u8(0) } }\nfn main() -> unit { unit }\n', lambda D: [c[2] for c in FAIL(D)["breaks"]["callers"]] == [True]),
 ("a4: the same assert twice", 'fn f(x: u8) -> u8 { x + u8(100) }\nfn g(x: u8) -> u8 { x + u8(100) }\nexport(c) fn go(x: u8) -> u8 { f(x) }\nexport(c) fn ho(x: u8) -> u8 { g(x) }\nfn main() -> unit { unit }\n', lambda D: [f["waits"] for f in D["failures"]] == [["f", "go"], ["g", "ho"]]),
 ("b6: the author wrote the same assert", 'fn h(x: u8) -> u8 { assert(x <= u8(200)); x + u8(1) }\nfn f(x: u8) -> u8 { x + u8(55) }\nexport(c) fn go(x: u8) -> u8 { h(x) }\nexport(c) fn ho(x: u8) -> u8 { f(x) }\nfn main() -> unit { unit }\n', lambda D: FAIL(D)["waits"] == ["f", "ho"]),
 ("b2: a fact of a loop goes by every condition", 'export(c) fn go(x: u8, y: u8) -> u8 { loop (i = u8(0), j = u8(1)) { if (i < u8(3)) { let p = j + x; continue(i + u8(1), y + u8(1)); } else { break j; } } }\nfn main() -> unit { unit }\n', lambda D: FAIL(D)["known_if"] == [1, 2]),
 ("the operand behind writes", "fn put(n: ref<write,u8>, x: u8) -> u8 { store(n, x); x }\nexport(c) fn go(nonnull n: ref<write,u8>, x: u8) -> u8 { store(n, u8(1)); read(n) + put(n, x) }\n", lambda D: not D["complete"] or not any("read(n) ==" in x for x in FAIL(D)["known"])),
 # Track T's (leftwork.py on d061f2c10): a name of a block that has ended
 ("the name of an arm is not the one behind it", "fn f(n: u8, k: u8) -> u8 { let m = if (k < u8(9)) { let n = k / u8(2); n } else { u8(1) }; n + u8(100) + m }\n", lambda D: FAIL(D)["breaks"]["whose"] == "n" and FAIL(D)["breaks"]["where"] == "parameter"),
 ("the name of a loan is not the one behind it", "fn f(n: u8, t: Array<u8,8>) -> u8 { let m = loan_read(t) { |q| let n = read(element(array_span(q), usize(0))); n / u8(9) }; n + u8(100) + m }\n", lambda D: FAIL(D)["breaks"]["where"] == "parameter"),
 # Track F's on 2cca40404 (f2677/rest/s1 to s4): the same name for another value
 ('s1: the name of an arm is that of a parameter', 'fn f(a: u8, o: Option<u8>) -> u8 { match o { None => { u8(0) }, Some(a) => { a + u8(100) }, } }\nexport(c) fn go(x: u8) -> u8 { f(u8(1), Option<u8>::Some(x)) }\nfn main() -> unit { unit }\n', lambda D: FAIL(D)["breaks"]["where"] == "unknown" and not any(c[2] for c in FAIL(D)["breaks"].get("callers", []))),
 ('s4: the name taken out of a struct is that of a parameter', 'struct S { k: u8 }\nfn f(a: u8, s: S) -> u8 { { let S { k: a } = s; a + u8(100) } }\nexport(c) fn go(x: u8) -> u8 { f(u8(1), S { k: x }) }\nfn main() -> unit { unit }\n', lambda D: FAIL(D)["breaks"]["where"] == "unknown" and not any(c[2] for c in FAIL(D)["breaks"].get("callers", []))),
 ('s2: the name is given anew behind the arms', 'export(c) fn go(x: u8, c: bool) -> u8 { let y = u8(1); let k = if (c) { u8(9) } else { u8(100) }; if (c) { let y = x; k + y } else { u8(0) } }\nfn main() -> unit { unit }\n', lambda D: FAIL(D)["breaks"]["where"] == "join" and [a[2] for a in FAIL(D)["breaks"]["arms"]] == [None, None]),
 ('s3: the same by a pattern', 'export(c) fn go(x: u8, c: bool, o: Option<u8>) -> u8 { let y = u8(1); let k = if (c) { u8(9) } else { u8(100) }; match o { None => { u8(0) }, Some(y) => { k + y }, } }\nfn main() -> unit { unit }\n', lambda D: FAIL(D)["breaks"]["where"] == "join" and [a[2] for a in FAIL(D)["breaks"]["arms"]] == [None, None]),
 ("the same words on both sides", "fn low(x: u8) -> u8 { x % u8(9) }\nexport(c) fn go(a: u8) -> u8 { low(a) - low(a) }\n", lambda D: D["complete"] and D["left"] == 1),
 ("two things are needed and the arm has one", "export(c) fn go(a: u8, b: u8) -> u8 { let k = if (a < u8(9)) { u8(4) } else { u8(99) }; k * b }\n", lambda D: FAIL(D)["breaks"]["need"] == "k <= u8(15)" and [a[2] for a in FAIL(D)["breaks"]["arms"]] == [True, False]),
 ("both bounds are asked of an arm", "export(c) fn go(a: i8) -> i8 { let k = if (a < i8(9)) { i8(4) } else { i8(-99) }; k * i8(3) }\n", lambda D: [a[2] for a in FAIL(D)["breaks"]["arms"]] == [True, False]),
 ("the place in memory is told whole", "fn go(s: span<read,u8>, k: u8) -> u8 { if (usize(0) < len(s)) { k + read(element(s, usize(0))) } else { u8(0) } }\n", lambda D: FAIL(D)["breaks"]["whose"] in ("element(s,usize(0))", "k")),
 ("the same as the first operand", "fn go(s: span<read,u8>, k: u8) -> u8 { if (usize(0) < len(s)) { read(element(s, usize(0))) + k } else { u8(0) } }\n", lambda D: FAIL(D)["breaks"]["whose"] == "element(s,usize(0))"),
]
# what F found (own1.nl): a function of the program's own may have the name of an operation, and writes all the same
OWN = """fn NAME(n: ref<write,u8>, x: u8) -> u8 { store(n, x); u8(1) }
fn two(a: u8, b: u8) -> u8 { b }
export(c) fn go(a: u8, nonnull n: ref<write,u8>) -> u8 { store(n, u8(3)); two(NAME(n, a), read(n) + u8(100)) }
fn main() -> unit { unit }
"""
F += [("own " + x, OWN.replace("NAME", x), lambda D: len(D["failures"]) == 1 and not D["failures"][0]["known"] and not any("== u8(3)" in w for w in map(str, D["failures"]))) for x in ("element", "subspan", "array_span", "len")]

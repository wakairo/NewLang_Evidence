#!/usr/bin/env python3
"""Programs that lack one ground (#2677, Track B). Each is a good program from which one thing that the proof needs was taken. What a tool has
to say of each was fixed before the tool was written. usage: examples.py --check NEWLANGC
Each: name, good program, (what is taken, what is there instead), [failure], whether that is all that is missing.
failure: (function, where the ground breaks, whose, {caller: whether it already holds there}, [facts that must be told as known], [facts that are not so])
where: parameter | result | loop | join | memory | C"""
import os, subprocess, sys, tempfile
T8 = "let t = Array<u8,8> { u8(2), u8(7), u8(1), u8(8), u8(2), u8(8), u8(1), u8(8) };"; AT = T8 + " loan_read(t) { |q| read(element(array_span(q), usize(%s))) }"
X = [
 ("sum", "fn add(a: u8, b: u8) -> u8 { if (a <= u8(255) - b) { a + b } else { u8(0) } }\nfn go(x: u8) -> u8 { add(x % u8(8), u8(3)) }\nfn far(x: u8) -> u8 { add(x, x) }\n",
  ("if (a <= u8(255) - b) { a + b } else { u8(0) }", "a + b"), [("add", "parameter", "a", {"go": True, "far": False}, [], ["a <= u8(254)", "b <= u8(254)"])], True),
 ("divide", "fn part(a: u8, n: u8) -> u8 { if (n != u8(0)) { a / n } else { u8(0) } }\nfn go(x: u8) -> u8 { part(x, u8(3)) }\n",
  ("if (n != u8(0)) { a / n } else { u8(0) }", "a / n"), [("part", "parameter", "n", {"go": True}, [], ["n != u8(0)"])], True),
 ("convert", "fn short(a: usize) -> u8 { if (a <= usize(255)) { u8(a) } else { u8(255) } }\nfn go(x: u8) -> u8 { short(usize(x)) }\n",
  ("if (a <= usize(255)) { u8(a) } else { u8(255) }", "u8(a)"), [("short", "parameter", "a", {"go": True}, [], ["a <= usize(255)"])], True),
 ("window", "fn rest(a: span<read,u8>, n: usize) -> usize { if (n <= len(a)) { len(subspan(a, n, len(a) - n)) } else { usize(0) } }\n",
  ("if (n <= len(a)) { len(subspan(a, n, len(a) - n)) } else { usize(0) }", "len(a) - n"), [("rest", "parameter", "n", {}, [], ["n <= len(a)"])], True),
 ("through a sum", "fn twice(x: u8) -> u8 { let y = x / u8(2); if (y < u8(100)) { y + y + u8(2) } else { u8(0) } }\n",
  ("if (y < u8(100)) { y + y + u8(2) } else { u8(0) }", "y + y + u8(2)"), [("twice", "parameter", "x", {}, ["y <= u8(127)"], ["y <= u8(126)"])], True),
 ("result", "fn low(x: u8) -> u8 { x % u8(8) }\nfn pick(x: u8) -> u8 { " + AT % "low(x)" + " }\nfn go(x: u8) -> u8 { pick(x) }\n",
  ("x % u8(8)", "x / u8(2)"), [("pick", "result", "low", {}, ["low(x) <= u8(127)"], ["low(x) <= u8(126)"])], True),
 ("result of a loop", "fn count(n: u8) -> u8 { loop (i = u8(0)) { if (i < n) { continue(i + u8(1)); } else { break i; } } }\nfn pick(n: u8) -> u8 { let k = count(n); if (k < u8(8)) { " + AT % "k" + " } else { u8(0) } }\n",
  ("if (k < u8(8)) { " + AT % "k" + " } else { u8(0) }", AT % "k"), [("pick", "result", "count", {}, [], ["k <= u8(7)"])], True),
 ("round", "fn walk(n: u8) -> u8 { loop (i = u8(0), j = u8(0)) { if (i < n) { if (j < u8(200)) { continue(i + u8(1), j + u8(3)); } else { break j; } } else { break j; } } }\n",
  ("if (j < u8(200)) { continue(i + u8(1), j + u8(3)); } else { break j; }", "continue(i + u8(1), j + u8(3));"), [("walk", "loop", "j", {}, ["i <= u8(254)"], ["j <= u8(252)"])], True),
 ("total", "fn total(a: span<read,u8>) -> u8 { loop (i = usize(0), s = u8(0)) { if (i < len(a)) { let x = read(element(a, i)); if (s <= u8(255) - x) { continue(i + usize(1), s + x); } else { break s; } } else { break s; } } }\n",
  ("if (s <= u8(255) - x) { continue(i + usize(1), s + x); } else { break s; }", "continue(i + usize(1), s + x);"), [("total", "loop", "s", {}, ["i < len(a)"], ["s <= u8(254)"])], True),
 ("one arm", "fn pick(c: bool, x: u8, y: u8) -> u8 { let k = if (c) { x % u8(8) } else { y % u8(8) }; " + AT % "k" + " }\n",
  ("y % u8(8)", "y"), [("pick", "join", "k", {}, [], ["k <= u8(7)", "k <= u8(254)"])], True),
 ("changed by a call", "fn bump(n: ref<write,u8>) -> unit { store(n, u8(9)); }\nfn pick(n: ref<write,u8>) -> u8 { if (read(n) < u8(8)) { let i = read(n); bump(n); " + AT % "i" + " } else { u8(0) } }\n",
  ("let i = read(n); bump(n);", "bump(n); let i = read(n);"), [("pick", "memory", "n", {}, [], ["i <= u8(7)"])], True),
 ("a field", "struct S { all: u8, n: u8 }\nfn room(s: ref<read,S>) -> u8 { let all = read(s@all); let n = read(s@n); if (n <= all) { all - n } else { u8(0) } }\n",
  ("if (n <= all) { all - n } else { u8(0) }", "all - n"), [("room", "memory", "s@n", {}, [], ["n <= all"])], True),
 ("from C", "unchecked extern(c) fn level(k: u8) -> u8;\nfn next(k: u8) -> u8 { let v = level(k); assert(v < u8(8)); v + u8(1) }\n",
  (" assert(v < u8(8));", ""), [("next", "C", "level", {}, [], ["v <= u8(254)"])], True),
 ("two at once", "fn both(a: u8, n: u8) -> u8 { if (n != u8(0)) { let q = a / n; if (q < u8(200)) { q + u8(50) } else { q } } else { u8(0) } }\nfn apart(y: u8) -> u8 { y / u8(2) }\n",
  ("if (n != u8(0)) { let q = a / n; if (q < u8(200)) { q + u8(50) } else { q } } else { u8(0) }", "let q = a / n; q + u8(50)"),
  [("both", "parameter", "n", {}, [], ["n != u8(0)"]), ("both", "parameter", "a", {}, [], ["q <= u8(205)"])], True),
 ("another kind of fault", "fn f(a: u8) -> u8 { a / u8(2) }\nfn g(a: u8) -> u8 { a }\n", ("a / u8(2)", "a / usize(2)"), [], False),
]
def bad(x): a, b = x[2]; assert x[1].count(a) == 1, x[0]; return x[1].replace(a, b)
if __name__ == "__main__":
    d = tempfile.mkdtemp(); wrong = 0
    for x in X:
        for what, t in (("good", x[1]), ("bad", bad(x))):
            p = f"{d}/a.nl"; open(p, "w").write(t); r = subprocess.run([sys.argv[2], "--check", p], capture_output=True, text=True); ok = (r.returncode == 0) == (what == "good"); wrong += not ok
            if not ok: print(what, x[0], r.stderr[:300])
    print(len(X), "examples,", wrong, "wrong"); sys.exit(wrong)

"""Examples that were added after the tool was written, where mutants.py showed that the fixed ones and truth.py do not look. The same form as examples.py."""
BUMP = "fn bump(n: ref<write,u8>, v: u8) -> unit { store(n, v); }\n"
X = [
 ("a condition that is no longer so", BUMP + "fn up(n: ref<write,u8>, v: u8) -> u8 { if (read(n) < u8(8)) { bump(n, v); let i = read(n); if (i < u8(255)) { i + u8(1) } else { u8(0) } } else { u8(0) } }\n",
  ("if (i < u8(255)) { i + u8(1) } else { u8(0) }", "i + u8(1)"), [("up", "memory", "n", {}, [], ["read(n) < u8(8)", "i <= u8(254)"])], True),
 ("the other arm", "fn f(a: u8, b: u8) -> u8 { if (a < b) { u8(0) } else { if (a < u8(255)) { a + u8(1) } else { a } } }\n",
  ("if (a < u8(255)) { a + u8(1) } else { a }", "a + u8(1)"), [("f", "parameter", "a", {}, ["!{ a < b }"], ["a < b", "a <= u8(254)"])], True),
]

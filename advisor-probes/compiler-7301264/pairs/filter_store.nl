fn f(s: span<write,u8>) -> usize { loop (i = usize(0), n = usize(0)) { if (i < len(s)) { let c = read(element(s, i)); if (c != u8(10)) { store(element(s, n), c); continue(i + usize(1), n + usize(1)); } else { continue(i + usize(1), n); } } else { break n; } } }
fn main() -> unit { unit }

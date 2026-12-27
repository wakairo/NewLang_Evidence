fn f(s: span<read,u8>) -> usize { loop (i = usize(0), n = usize(0)) { if (i < len(s) && n <= i) { if (read(element(s, i)) == u8(10)) { continue(i + usize(1), n + usize(1)); } else { continue(i + usize(1), n); } } else { break n; } } }
fn main() -> unit { unit }

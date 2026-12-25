fn f(s: span<read,u8>, t: span<read,u8>, i: usize, n: usize, c: bool) -> u8 { let e = loop (k = usize(0)) { if (k < len(s)) { if (c) { break k; } else { continue(k+usize(1)); } } else { break k; } }; read(element(s,e)) }
fn main() -> unit { unit }

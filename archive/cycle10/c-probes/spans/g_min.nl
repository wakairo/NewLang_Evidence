fn f(s: span<read,u8>, t: span<read,u8>, i: usize, n: usize, c: bool) -> u8 { let e = if (len(s) < len(t)) { len(s) } else { len(t) }; if (i < e) { if (i < len(s)) { read(element(s,i)) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }

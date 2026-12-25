fn f(s: span<read,u8>, t: span<read,u8>, i: usize, n: usize, c: bool) -> u8 { let e = if (c) { len(s) } else { len(t) }; if (i < e) { read(element(s,i)) } else { u8(0) } }
fn main() -> unit { unit }

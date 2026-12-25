fn f(s: span<read,u8>, t: span<read,u8>, i: usize, n: usize, c: bool) -> u8 { if (len(s) >= usize(4)) { let m = if (c) { usize(4) } else { i }; if (m <= len(s)) { if (c) { u8(1) } else { read(element(s, usize(4))) } } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }

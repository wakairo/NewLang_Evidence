fn f(s: span<read,u8>, t: span<read,u8>, i: usize, n: usize, c: bool) -> u8 { if (i <= len(s)) { if (n <= len(s)) { let k = subspan(s, i, n); u8(1) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }

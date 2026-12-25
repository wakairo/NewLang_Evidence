fn f(s: span<read,u8>, t: span<read,u8>, i: usize, n: usize, c: bool) -> u8 { if (n <= len(s)) { let k = subspan(s, n, len(s)-n); if (i < len(k)) { read(element(k,i)) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }

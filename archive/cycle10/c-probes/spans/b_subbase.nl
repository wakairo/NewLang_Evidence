fn f(s: span<read,u8>, t: span<read,u8>, i: usize, n: usize, c: bool) -> u8 { if (n <= len(s)) { let k = subspan(s, usize(0), n); if (i < len(s)) { read(element(k,i)) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }

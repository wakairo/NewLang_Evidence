fn f(s: span<read,u8>, t: span<read,u8>, i: usize, n: usize, c: bool) -> u8 { if (c && i < len(s)) { u8(1) } else { read(element(s,i)) } }
fn main() -> unit { unit }

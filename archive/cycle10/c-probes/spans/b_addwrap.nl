fn f(s: span<read,u8>, t: span<read,u8>, i: usize, n: usize, c: bool) -> u8 { if (i + n < len(s)) { read(element(s,i)) } else { u8(0) } }
fn main() -> unit { unit }

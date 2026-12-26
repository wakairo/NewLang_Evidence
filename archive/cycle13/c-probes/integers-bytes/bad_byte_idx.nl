fn f(b: byte, t: span<read,u8>) -> u8 { if (len(t) == usize(255)) { read(element(t, usize(u8(b)))) } else { u8(0) } }
fn main() -> unit { unit }

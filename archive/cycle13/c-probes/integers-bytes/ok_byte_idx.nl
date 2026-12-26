fn f(b: byte, t: span<read,u8>) -> u8 { if (len(t) == usize(256)) { let k = u8(b); let i = usize(k); read(element(t, i)) } else { u8(0) } }
fn main() -> unit { unit }

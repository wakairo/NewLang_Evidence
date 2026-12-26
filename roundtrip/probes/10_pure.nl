fn c_size() -> usize { usize(4) }
fn f(a: span<read,u8>) -> u8 { if (len(a) == usize(4)) { read(element(a, c_size() - usize(1))) } else { u8(0) } }
fn main() -> unit { unit }

fn low(n: usize) -> u8 { if (n < usize(256)) { u8(n) } else { u8(0) } }
fn main() -> unit { let x = low(usize(200)); assert(x == u8(200)); unit }

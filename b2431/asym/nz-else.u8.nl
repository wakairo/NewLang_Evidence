fn f(x: u8) -> u8 { if (x == u8(0)) { u8(4) } else { let a = u8(12) / x; a } }
fn main() -> unit { let q = f(u8(3)); assert(q == u8(4)); unit }

fn f(x: u8) -> u8 { if (x > u8(0) && x < u8(9)) { let d = x + u8(1); assert(d != u8(0)); let a = u8(16) / d; a } else { u8(4) } }
fn main() -> unit { let q = f(u8(3)); assert(q == u8(4)); unit }

fn f(x: u8) -> u8 { if (u8(0) < x) { if (x < u8(9)) { let d = x + u8(1); u8(16) / d } else { u8(1) } } else { u8(0) } }
fn main() -> unit { let q0 = f(u8(3)); assert(q0 == u8(4)); unit }

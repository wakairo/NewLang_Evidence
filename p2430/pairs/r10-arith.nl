fn f(x: u8) -> u8 { if (x < u8(9)) { let a = x + u8(1); a + u8(1) } else { u8(10) } }
fn main() -> unit { let q0 = f(u8(3)); assert(q0 == u8(5)); unit }

fn f(x: u16) -> u16 { if (x < u16(9)) { let a = x + u16(1); a + u16(1) } else { u16(10) } }
fn main() -> unit { let q0 = f(u16(3)); assert(q0 == u16(5)); unit }

struct P { a: u16, b: u16 }
fn f(x: u16) -> u16 { let p = P { a: x, b: x }; if (p@a < u16(9)) { p@a + u16(1) } else { u16(0) } }
fn main() -> unit { let q0 = f(u16(3)); assert(q0 == u16(4)); unit }

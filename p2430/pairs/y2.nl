struct P { a: u8, b: u8 }
fn f(x: u8) -> u8 { let p = P { a: x, b: x }; if (p@a < u8(9)) { p@a + u8(1) } else { u8(0) } }
fn main() -> unit { let q0 = f(u8(3)); assert(q0 == u8(4)); unit }
